import requests

class CurrencyConverter:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://v6.exchangerate-api.com/v6"

    def convert(self, amount, from_currency, to_currency):
        url = f"{self.base_url}/{self.api_key}/pair/{from_currency}/{to_currency}/{amount}"
        response = requests.get(url)
        data = response.json()
        if data.get("result") == "success":
            return data["conversion_result"]
        else:
            raise ValueError("Currency conversion failed. Check API key or currency codes.")

if __name__ == "__main__":
    API_KEY = "157281a08ccdd4387540577a"  # Replace with your actual key
    converter = CurrencyConverter(API_KEY)

    print("💱 Currency Converter")
    amount = float(input("Enter amount: "))
    from_curr = input("From currency (e.g. USD): ").upper()
    to_curr = input("To currency (e.g. INR): ").upper()

    try:
        result = converter.convert(amount, from_curr, to_curr)
        print(f"{amount} {from_curr} = {result:.2f} {to_curr}")
    except Exception as e:
        print("Error:", e)
