"""基于本机 Docker 容器的 Deep Agents Sandbox Backend，供第 12、13 节复用。"""

import io
import subprocess
import tarfile
from pathlib import Path
from uuid import uuid4

from deepagents.backends.sandbox import (
    BaseSandbox,
    ExecuteResponse,
    FileDownloadResponse,
    FileUploadResponse,
)


class DockerSandbox(BaseSandbox):
    """基于本机 Docker 容器的 Deep Agents Sandbox Backend。

    镜像中必须包含 python3：BaseSandbox 的 ls、read、glob、grep、edit 等文件操作
    会生成 `python3 -c` 脚本并通过 execute 在容器内执行。
    """

    def __init__(self, container: str, *, default_timeout: int = 60, max_output_chars: int = 20000):
        self.container = container
        self.default_timeout = default_timeout
        self.max_output_chars = max_output_chars

    @classmethod
    def start(cls, image: str = "python:3.12-slim", *, network: str = "none", **kwargs) -> "DockerSandbox":
        """启动一个权限收紧的容器，并返回对应的 Backend。"""
        name = f"deepagents-sandbox-{uuid4().hex[:8]}"
        subprocess.run(
            [
                "docker", "run", "-d", "--rm", "--name", name,
                "--network", network,
                "--memory", "512m", "--cpus", "1", "--pids-limit", "128",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--read-only",
                "--tmpfs", "/tmp:rw,size=64m",
                "--tmpfs", "/workspace:rw,uid=1000,gid=1000,size=256m",
                "--user", "1000:1000", "-e", "HOME=/workspace", "-w", "/workspace",
                image, "sleep", "infinity",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return cls(name, **kwargs)

    @property
    def id(self) -> str:
        return self.container

    def execute(self, command: str, *, timeout: int | None = None) -> ExecuteResponse:
        timeout = timeout or self.default_timeout
        try:
            proc = subprocess.run(
                ["docker", "exec", "-w", "/workspace", self.container, "/bin/sh", "-c", command],
                capture_output=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return ExecuteResponse(output=f"命令超时（{timeout}s）", exit_code=124)

        output = proc.stdout.decode(errors="replace")
        if proc.stderr:
            output += ("\n" if output else "") + proc.stderr.decode(errors="replace")
        return ExecuteResponse(
            output=output[: self.max_output_chars],
            exit_code=proc.returncode,
            truncated=len(output) > self.max_output_chars,
        )

    def upload_files(self, files: list[tuple[str, bytes]]) -> list[FileUploadResponse]:
        responses = []
        for path, content in files:
            proc = subprocess.run(
                ["docker", "exec", "-i", self.container, "/bin/sh", "-c",
                 'mkdir -p "$(dirname "$1")" && cat > "$1"', "_", path],
                input=content,
                capture_output=True,
            )
            stderr = proc.stderr.decode(errors="replace")
            if proc.returncode == 0:
                error = None
            elif "Permission denied" in stderr or "Read-only" in stderr:
                error = "permission_denied"
            else:
                error = stderr.strip() or "upload failed"
            responses.append(FileUploadResponse(path=path, error=error))
        return responses

    def download_files(self, paths: list[str]) -> list[FileDownloadResponse]:
        responses = []
        for path in paths:
            proc = subprocess.run(["docker", "exec", self.container, "cat", "--", path], capture_output=True)
            if proc.returncode == 0:
                responses.append(FileDownloadResponse(path=path, content=proc.stdout))
                continue
            stderr = proc.stderr.decode(errors="replace")
            if "No such file" in stderr:
                error = "file_not_found"
            elif "Is a directory" in stderr:
                error = "is_directory"
            else:
                error = stderr.strip()
            responses.append(FileDownloadResponse(path=path, error=error))
        return responses

    def upload_directory(self, local_dir: str | Path, remote_dir: str) -> int:
        """把本机目录打成 tar 包上传，并在容器内解压到 remote_dir，返回文件数。"""
        local_dir = Path(local_dir)
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as archive:
            for path in sorted(local_dir.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    archive.add(path, arcname=path.relative_to(local_dir).as_posix())
        archive_path = f"/tmp/upload-{uuid4().hex[:8]}.tar"
        [response] = self.upload_files([(archive_path, buffer.getvalue())])
        if response.error:
            raise RuntimeError(f"上传失败：{response.error}")
        result = self.execute(
            f"mkdir -p {remote_dir} && tar -xf {archive_path} -C {remote_dir} && rm {archive_path} "
            f"&& find {remote_dir} -type f | wc -l"
        )
        if result.exit_code != 0:
            raise RuntimeError(f"解压失败：{result.output}")
        return int(result.output.strip())

    def stop(self) -> None:
        """删除容器，释放资源；/workspace 中的内容随之消失。"""
        subprocess.run(["docker", "rm", "-f", self.container], capture_output=True)

    def __enter__(self) -> "DockerSandbox":
        return self

    def __exit__(self, *exc) -> None:
        self.stop()
