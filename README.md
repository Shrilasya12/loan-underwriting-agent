# Loan Underwriting AI Agent

An automated system that reads loan policy PDFs and evaluates applications. Built for the Athena Intelligence technical assessment.

## What It Does

Takes a PDF with lending rules (credit scores, income limits, DTI ratios) and loan applications as JSON, then returns approve/deny decisions with detailed reasoning.

## Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Add your Gemini API key to .env
echo "GEMINI_API_KEY=your_key_here" > .env

# Run it
python main.py
```

Get a free API key here: https://aistudio.google.com/api-keys

## How I Built This

### The Stack

- **Python 3.9+** - Easy to work with, great libraries
- **Google Gemini 2.5 Flash** - Free tier, good at understanding policy documents
- **PyPDF2** - Simple PDF text extraction
- **python-dotenv** - Environment variable management

### Why These Choices?

I went with Gemini instead of OpenAI because:
- No credit card needed for testing
- Fast response times
- Handles the complex reasoning needed for policy interpretation

I could've hard-coded all the policy rules, but that felt wrong. Real lending policies change all the time, and this approach is way more flexible. The LLM reads the PDF and applies the rules - means I can swap in a totally different policy without touching the code.

## Problems I Hit (and Fixed)

### Issue #1: API Compatibility Hell
Started with `google-generativeai==0.3.2` from the requirements template. Kept getting 404 errors for every model name I tried. Turns out that old version doesn't support the newer Gemini models.

**Fix:** Upgraded to 0.8.5, wrote a test script to list available models, found `models/gemini-2.5-flash` works perfectly.

### Issue #2: Safety Filters Blocking Everything
First run, everything failed with "dangerous_content" errors. Gemini thought financial policy language was harmful content.

**Fix:** Took a while to figure out the right safety settings format. Had to import `HarmCategory` and `HarmBlockThreshold` enums and set them properly. Financial analysis isn't dangerous, but the filters needed convincing.

### Issue #3: Responses Getting Cut Off
The last test case kept failing - JSON was incomplete, cut off mid-string. 

**Fix:** Default token limit was 2048, bumped it to 4096. Now all responses complete properly.

## Project Structure
```
loan-underwriting-agent/
├── main.py              # Runs everything, prints results
├── pdf_parser.py        # Extracts text from PDF
├── underwriter.py       # LLM logic, prompt engineering
├── requirements.txt     # Dependencies
├── .env                 # API key (not committed)
├── loan_policy.pdf      # Policy document
└── README.md            # This file
```

## How It Works

1. **Load Policy**: Extract all text from the PDF using PyPDF2
2. **Validate Application**: Check all required fields are present and make sense
3. **Build Prompt**: Send policy text + application data to Gemini with specific instructions
4. **Parse Response**: Extract JSON decision with reasoning
5. **Validate Output**: Make sure the LLM didn't hallucinate or mess up calculations

The prompt tells Gemini to:
- Calculate DTI ratio
- Determine risk tier from credit score
- Check against policy requirements
- Apply special rules (first-time buyers, self-employed, etc.)
- Return structured JSON

## Testing

Included 4 test cases covering:
- Medium risk, borderline DTI (approved)
- Low risk, first-time buyer (approved)  
- High risk, low income (denied)
- High risk, self-employed, insufficient history (denied)

All pass consistently with the safety settings configured correctly.

## What I'd Do Next

If this were going to production:

**Immediate:**
- Add retry logic with exponential backoff
- Cache the policy parsing (no need to re-read PDF every time)
- Independent DTI validation (don't trust LLM math blindly)

**Soon:**
- Build a REST API (FastAPI probably)
- PostgreSQL for storing decisions and audit logs
- Email notifications for approvals/denials

**Later:**
- Support multiple policy versions
- Dashboard for reviewing decisions
- Integration with actual credit bureaus
- Compliance reporting for regulators

## Known Limitations

- PDF parsing can be messy with complex layouts
- LLMs occasionally make calculation errors (needs validation layer)
- Free tier has rate limits (fine for demo, not production)
- No database, everything's in memory
- Processes one application at a time (could parallelize)



## Running Custom Tests

Want to test your own applications? Edit `main.py` and add to the `custom_test_cases.py` list:
```python
{
    "applicantId": "APP_005",
    "requestedAmount": 300000,
    "annualIncome": 95000,
    "monthlyDebt": 2500,
    "creditScore": 720,
    "employmentMonths": 30,
    "isFirstTimeBuyer": False,
    "isSelfEmployed": False
}
```




**Built by Shrilasya Alapati**  
For Athena Intelligence Technical Assessment  
October 2025
