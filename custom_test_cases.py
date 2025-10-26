"""
Custom test cases I created to validate edge cases in the policy
"""

custom_applications = [
    {
        "applicantId": "APP_CUSTOM_001",
        "requestedAmount": 200000,
        "annualIncome": 65000,
        "monthlyDebt": 1600,  # DTI = 29.5% - borderline for medium risk
        "creditScore": 680,
        "employmentMonths": 18,
        "isFirstTimeBuyer": True,  # Testing first-time buyer leniency
        "isSelfEmployed": False
    },
    {
        "applicantId": "APP_CUSTOM_002",
        "requestedAmount": 300000,
        "annualIncome": 155000,  # Just above $150k threshold
        "monthlyDebt": 3200,  # DTI = 24.8% - just under 25% for high risk
        "creditScore": 645,
        "employmentMonths": 25,
        "isFirstTimeBuyer": False,
        "isSelfEmployed": False
    },
    {
        "applicantId": "APP_CUSTOM_003",
        "requestedAmount": 275000,
        "annualIncome": 95000,
        "monthlyDebt": 2800,
        "creditScore": 730,
        "employmentMonths": 15,
        "isFirstTimeBuyer": False,
        "isSelfEmployed": True  # Testing self-employed with low-risk score
    }
]