SELECTORS = {
    "login": {
        "username": "#email",
        "password": "#password",
        "submit": 'button[type="submit"]',
    },
    "mfa": {
        "code": 'input[data-input-otp="true"]',
        "submit": 'button[type="submit"]',
    },
    "account": {
        "bank_routing": "#bank-routing",
        "account_number": "#bank-account",
        "card_holder": "#card-holder",
        "card_number": "#card-number",
        "expiry_month": "#card-exp-month",
        "expiry_year": "#card-exp-year",
        "cvc": "#card-cvc",
        "save_bank": 'button:has-text("Save Banking Details")',
        "save_card": 'button:has-text("Save Payment Method")',
    },
    "summary": {
        "bank_routing": '[data-testid="bank-saved-info"]',
        "account_number": '[data-testid="bank-saved-info"]',
        "card_number": '[data-testid="payment-saved-info"]',
    },
}
