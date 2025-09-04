class SIPCalculator:
    def __init__(self, monthly_investment, annual_return_rate, years, step_up_percent=0):
        self.monthly_investment = monthly_investment
        self.annual_return_rate = annual_return_rate
        self.years = years
        self.step_up_percent = step_up_percent  # % increase in SIP per year

    def calculate_sip(self):
        months = self.years * 12
        monthly_rate = self.annual_return_rate / 100 / 12
        total_investment = 0
        future_value = 0
        current_monthly_investment = self.monthly_investment

        yearly_summary = []

        for month in range(1, months + 1):
            # Corrected compounding formula
            future_value += current_monthly_investment * ((1 + monthly_rate) ** (months - month))
            total_investment += current_monthly_investment

            # Step-up yearly
            if month % 12 == 0:
                # Save yearly summary
                yearly_summary.append({
                    "year": month // 12,
                    "monthly_sip": current_monthly_investment,
                    "total_invested": total_investment,
                    "corpus": future_value,
                    "profit": future_value - total_investment
                })

                # Apply step-up for next year
                if self.step_up_percent > 0:
                    current_monthly_investment *= (1 + self.step_up_percent / 100)

        profit = future_value - total_investment
        return {
            "total_investment": total_investment,
            "future_value": future_value,
            "profit": profit,
            "yearly_summary": yearly_summary
        }


if __name__ == "__main__":
    print("📈 SIP Calculator with Step-up Option")
    monthly = float(input("Enter monthly investment: ₹"))
    rate = float(input("Enter expected annual return rate (%): "))
    years = int(input("Enter investment period (years): "))
    step_up = float(input("Enter step-up percentage per year (0 for none): "))

    sip = SIPCalculator(monthly, rate, years, step_up)
    result = sip.calculate_sip()

    print("\n--- SIP Result ---")
    print(f"Total Investment: ₹{result['total_investment']:.2f}")
    print(f"Future Value: ₹{result['future_value']:.2f}")
    print(f"Profit: ₹{result['profit']:.2f}")

    print("\n--- Yearly Breakdown ---")
    print(f"{'Year':<6}{'Monthly SIP':<15}{'Total Invested':<18}{'Corpus':<18}{'Profit':<18}")
    for year_data in result['yearly_summary']:
        print(f"{year_data['year']:<6}₹{year_data['monthly_sip']:<14.2f}₹{year_data['total_invested']:<17.2f}₹{year_data['corpus']:<17.2f}₹{year_data['profit']:<17.2f}")
