import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Configure Gemini with API key
api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")
genai.configure(api_key=api_key)

def analyze_loan_application(policy_text, application_data):
    """
    Analyze a loan application against policy guidelines using Gemini AI.
    
    Args:
        policy_text: Text extracted from policy PDF
        application_data: Dictionary containing application details
        
    Returns:
        dict: Decision with reasoning and risk level
    """
    
    # Calculate DTI for reference
    dti_ratio = (application_data['monthlyDebt'] * 12) / application_data['annualIncome'] * 100
    
    prompt = f"""You are a loan underwriting AI assistant. You must analyze a loan application against the provided policy guidelines.

LOAN POLICY GUIDELINES:
{policy_text}

LOAN APPLICATION DATA:
{json.dumps(application_data, indent=2)}

INSTRUCTIONS:
1. Carefully read the policy guidelines above
2. Calculate the debt-to-income (DTI) ratio: (monthlyDebt * 12) / annualIncome * 100
3. Determine the applicant's risk level based on their credit score according to the policy
4. Check if the applicant meets ALL requirements for their risk level
5. Apply any special case rules if applicable (first-time buyer, self-employed, etc.)
6. Make a clear approve/deny decision

IMPORTANT CALCULATION:
- Monthly Debt: ${application_data['monthlyDebt']}
- Annual Income: ${application_data['annualIncome']}
- DTI Ratio: {dti_ratio:.2f}%

OUTPUT REQUIREMENTS:
You must respond with ONLY valid JSON in this exact format:
{{
  "decision": "approved" or "denied",
  "reasoning": "Step-by-step explanation of your decision with specific numbers",
  "riskLevel": "low" or "medium" or "high",
  "dtiRatio": {dti_ratio:.2f},
  "appliedRules": ["list of specific policy rules you applied"],
  "warnings": ["any concerns or edge cases, empty array if none"]
}}

Think through this step-by-step and provide your analysis as valid JSON only."""

    try:
        # Use Gemini model - trying multiple model names for compatibility
        model_names = [
            'models/gemini-2.5-flash',
            'models/gemini-flash-latest',
            'models/gemini-pro-latest'
        ]
        
        response = None
        last_error = None
        
        # Configure safety settings to be permissive for financial analysis
        safety_settings = {
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }
        
        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(
                    prompt,
                    generation_config={
                        'temperature': 0,
                        'top_p': 1,
                        'top_k': 1,
                        'max_output_tokens': 4096,
                    },
                    safety_settings=safety_settings
                )
                break  # Success! Exit the loop
            except Exception as e:
                last_error = e
                continue  # Try next model name
        
        if response is None:
            raise Exception(f"All model names failed. Last error: {last_error}")
        
        # Extract text and clean it
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith('```json'):
            response_text = response_text.replace('```json', '').replace('```', '').strip()
        elif response_text.startswith('```'):
            response_text = response_text.replace('```', '').strip()
        
        # Parse JSON
        result = json.loads(response_text)
        
        # Validate the response structure
        required_fields = ['decision', 'reasoning', 'riskLevel', 'dtiRatio']
        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate decision value
        if result['decision'] not in ['approved', 'denied']:
            raise ValueError(f"Invalid decision value: {result['decision']}")
        
        # Validate risk level
        if result['riskLevel'] not in ['low', 'medium', 'high']:
            raise ValueError(f"Invalid risk level: {result['riskLevel']}")
        
        return result
    
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        print(f"Raw response: {response_text}")
        raise Exception("AI returned invalid JSON format")
    
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        raise


def validate_application(app_data):
    """
    Validate application data has all required fields and valid values.
    
    Args:
        app_data: Dictionary with application details
        
    Raises:
        ValueError: If validation fails
    """
    required_fields = [
        'applicantId', 'annualIncome', 'monthlyDebt', 
        'creditScore', 'employmentMonths'
    ]
    
    for field in required_fields:
        if field not in app_data:
            raise ValueError(f"Missing required field: {field}")
    
    # Business logic validation
    if app_data['annualIncome'] <= 0:
        raise ValueError("Annual income must be positive")
    
    if app_data['monthlyDebt'] < 0:
        raise ValueError("Monthly debt cannot be negative")
    
    if app_data['creditScore'] < 300 or app_data['creditScore'] > 850:
        raise ValueError("Credit score must be between 300-850")
    
    if app_data['employmentMonths'] < 0:
        raise ValueError("Employment months cannot be negative")