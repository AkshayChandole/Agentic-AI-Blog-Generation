import uvicorn
from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from src.graphs.graph_builder import GraphBuilder
from src.llms.gemini_llm import GeminiLLM
import os
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(title="Blog Generation API", version="1.0.0")
os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGCHAIN_API_KEY", "")

# Supported languages
SUPPORTED_LANGUAGES = ["Hindi", "Marathi"]

# Request model for validation
class BlogGenerationRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=500, description="Blog topic")
    language: str = Field(default="Hindi", description="Target language for blog")
    
    @field_validator('language')
    def validate_language(cls, v):
        if v not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Language must be one of {SUPPORTED_LANGUAGES}")
        return v

# Response models
class SuccessResponse(BaseModel):
    status: str = "success"
    data: dict

class ErrorResponse(BaseModel):
    status: str = "error"
    error: str
    details: str = None

@app.post("/generate_blog/", response_model=SuccessResponse)
async def generate_blog(request: BlogGenerationRequest):
    """
    Endpoint to generate a blog based on the provided topic and optional language.
    
    Args:
        request: BlogGenerationRequest with topic and optional language
        
    Returns:
        Generated blog with title and content
    """
    try:
        # Validate input
        if not request.topic or not request.topic.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Topic cannot be empty"
            )
        
        logger.info(f"Generating blog for topic: {request.topic}, language: {request.language}")
        
        # Initialize LLM
        try:
            llm_instance = GeminiLLM()
            llm = llm_instance.get_llm()
        except ValueError as e:
            logger.error(f"LLM initialization failed: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to initialize LLM: {str(e)}"
            )
        except Exception as e:
            logger.error(f"Unexpected error during LLM initialization: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to initialize language model"
            )
        
        # Build and execute graph
        try:
            graph_builder = GraphBuilder(llm)
            
            if request.language and request.language in SUPPORTED_LANGUAGES:
                graph = graph_builder.setup_graph(usecase="language")
                state = graph.invoke({
                    "topic": request.topic.strip(),
                    "language": request.language
                })
            else:
                graph = graph_builder.setup_graph(usecase="topic")
                state = graph.invoke({"topic": request.topic.strip()})
            
            logger.info(f"Blog generation successful for topic: {request.topic}")
            return SuccessResponse(data=state)
            
        except Exception as e:
            logger.error(f"Graph execution failed: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate blog: {str(e)}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in generate_blog endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while generating the blog"
        )

@app.get("/health/")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status="error",
            error=exc.detail
        ).dict()
    )

if __name__ == "__main__":
    uvicorn.run("app:app", host="localhost", port=8000, reload=True)