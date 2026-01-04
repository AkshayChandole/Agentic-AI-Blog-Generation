from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import os
import logging

logger = logging.getLogger(__name__)

class GeminiLLM:
    """
    Wrapper class for Google Gemini LLM initialization and configuration.
    Handles specific exceptions and provides helpful error messages.
    """
    
    def __init__(self):
        load_dotenv()
        
    def get_llm(self) -> ChatGoogleGenerativeAI:
        """
        Initialize and return the Gemini LLM instance.
        
        Returns:
            ChatGoogleGenerativeAI: Configured Gemini LLM instance
            
        Raises:
            ValueError: If API key is missing, invalid, or LLM initialization fails
        """
        try:
            api_key = os.getenv("GEMINI_API_KEY")
            
            # Check if API key exists
            if not api_key:
                logger.error("GEMINI_API_KEY environment variable not found")
                raise ValueError(
                    "GEMINI_API_KEY is not set. Please add it to your .env file."
                )
            
            # Check if API key is valid
            if not isinstance(api_key, str) or len(api_key.strip()) == 0:
                logger.error("GEMINI_API_KEY is empty or invalid")
                raise ValueError(
                    "GEMINI_API_KEY is empty or invalid. Please check your .env file."
                )
            
            # Set the API key in environment
            os.environ["GOOGLE_API_KEY"] = api_key
            
            # Initialize Gemini LLM
            llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                api_key=api_key,
                temperature=0.7
            )
            
            logger.info("Gemini LLM initialized successfully")
            return llm
            
        except ValueError as e:
            # Configuration/validation errors
            logger.error(f"Configuration error in GeminiLLM: {str(e)}")
            raise
            
        except ImportError as e:
            logger.error(f"Required library not found: {str(e)}")
            raise ValueError(
                "langchain-google-genai library is not installed. "
                "Please install it using: pip install langchain-google-genai"
            )
            
        except Exception as e:
            # Catch all other exceptions (network, API errors, etc.)
            logger.error(f"Unexpected error initializing Gemini LLM: {str(e)}")
            raise ValueError(
                f"Failed to initialize Gemini LLM: {str(e)}. "
                "Please check your API key, network connection, and Google API status."
            )