from weather import get_weather


def main() -> None:
    city = "北京"
    print(get_weather(city))


if __name__ == "__main__":
    main()
