import json
import sys
from pdf_parser import extract_text_from_pdf
from underwriter import analyze_loan_application, validate_application

def print_decision(decision, application):
    """Pretty print the underwriting decision"""
    print("\n" + "="*70)
    print(f"UNDERWRITING DECISION - Application {application['applicantId']}")
    print("="*70)
    
    # Application summary
    print(f"\n📋 Application Summary:")
    print(f"   Applicant ID: {application['applicantId']}")
    print(f"   Requested Amount: ${application.get('requestedAmount', 'N/A'):,}")
    print(f"   Annual Income: ${application['annualIncome']:,}")
    print(f"   Monthly Debt: ${application['monthlyDebt']:,}")
    print(f"   Credit Score: {application['creditScore']}")
    print(f"   Employment: {application['employmentMonths']} months")
    print(f"   First-time Buyer: {'Yes' if application.get('isFirstTimeBuyer', False) else 'No'}")
    print(f"   Self-employed: {'Yes' if application.get('isSelfEmployed', False) else 'No'}")
    
    # Decision
    decision_emoji = "✅" if decision['decision'] == 'approved' else "❌"
    print(f"\n{decision_emoji} DECISION: {decision['decision'].upper()}")
    print(f"⚠️  RISK LEVEL: {decision['riskLevel'].upper()}")
    print(f"📊 DTI RATIO: {decision['dtiRatio']:.2f}%")
    
    # Reasoning
    print(f"\n💭 Reasoning:")
    reasoning_lines = decision['reasoning'].split('\n')
    for line in reasoning_lines:
        if line.strip():
            print(f"   {line.strip()}")
    
    # Applied rules
    if 'appliedRules' in decision and decision['appliedRules']:
        print(f"\n📜 Applied Rules:")
        for rule in decision['appliedRules']:
            print(f"   • {rule}")
    
    # Warnings
    if 'warnings' in decision and decision['warnings']:
        print(f"\n⚠️  Warnings:")
        for warning in decision['warnings']:
            print(f"   • {warning}")
    
    print("="*70 + "\n")


def process_application(policy_text, application):
    """Process a single loan application"""
    try:
        # Validate application data
        validate_application(application)
        
        print(f"\n🔍 Analyzing application {application['applicantId']}...")
        
        # Get decision from AI agent
        decision = analyze_loan_application(policy_text, application)
        
        # Display result
        print_decision(decision, application)
        
        return decision
        
    except ValueError as e:
        print(f"❌ Validation Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error processing application: {e}")
        return None


def main():
    """Main application entry point"""
    
    print("="*70)
    print("🏦 LOAN UNDERWRITING AI AGENT")
    print("="*70)
    
    # Load the policy PDF
    print("\n📄 Loading loan policy PDF...")
    try:
        policy_text = extract_text_from_pdf('loan_policy.pdf')
        print("✅ Policy loaded successfully!\n")
    except Exception as e:
        print(f"❌ Error loading policy PDF: {e}")
        print("\nMake sure 'loan_policy.pdf' is in the same directory as this script.")
        sys.exit(1)
    
    # Sample loan applications
    test_applications = [
        {
            "applicantId": "APP_001",
            "requestedAmount": 250000,
            "annualIncome": 85000,
            "monthlyDebt": 2100,
            "creditScore": 690,
            "employmentMonths": 18,
            "isFirstTimeBuyer": False,
            "isSelfEmployed": False
        },
        {
            "applicantId": "APP_002",
            "requestedAmount": 350000,
            "annualIncome": 120000,
            "monthlyDebt": 3500,
            "creditScore": 750,
            "employmentMonths": 36,
            "isFirstTimeBuyer": True,
            "isSelfEmployed": False
        },
        {
            "applicantId": "APP_003",
            "requestedAmount": 180000,
            "annualIncome": 45000,
            "monthlyDebt": 1800,
            "creditScore": 620,
            "employmentMonths": 24,
            "isFirstTimeBuyer": False,
            "isSelfEmployed": False
        },
        {
            "applicantId": "APP_004",
            "requestedAmount": 400000,
            "annualIncome": 160000,
            "monthlyDebt": 5000,
            "creditScore": 640,
            "employmentMonths": 20,
            "isFirstTimeBuyer": False,
            "isSelfEmployed": True
        }
    ]
    
    # Process all applications
    results = []
    for application in test_applications:
        result = process_application(policy_text, application)
        if result:
            results.append({
                'applicantId': application['applicantId'],
                'decision': result
            })
    
    # Summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    approved = sum(1 for r in results if r['decision']['decision'] == 'approved')
    denied = sum(1 for r in results if r['decision']['decision'] == 'denied')
    print(f"Total Applications Processed: {len(results)}")
    print(f"✅ Approved: {approved}")
    print(f"❌ Denied: {denied}")
    print("="*70 + "\n")
    
    # Save results to file
    with open('underwriting_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print("💾 Results saved to 'underwriting_results.json'\n")


if __name__ == "__main__":
    main()