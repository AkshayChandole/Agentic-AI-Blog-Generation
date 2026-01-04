from langchain_core.messages import HumanMessage
from src.states.blogstate import Blog, BlogState
import logging

logger = logging.getLogger(__name__)

class BlogNode:
    """
    Class to represent the blog node in the application.
    Handles blog generation and translation with proper validation.
    """
    
    def __init__(self, llm):
        self.llm = llm
    
    def title_creation(self, state: BlogState) -> dict:
        """
        Generate a blog title based on the given topic.
        
        Args:
            state: BlogState containing the topic
            
        Returns:
            Dictionary with blog title
            
        Raises:
            ValueError: If topic is missing or empty
        """
        try:
            # Validate input
            if "topic" not in state:
                raise ValueError("Topic not found in state")
            
            topic = state.get("topic", "").strip()
            if not topic:
                raise ValueError("Topic cannot be empty")
            
            prompt = """
                    You are an expert blog writer.
                    Given the topic: {topic}, generate a catchy and relevant blog title in single line.
                    """
            
            system_message = prompt.format(topic=topic)
            response = self.llm.invoke(system_message)
            
            if not response or not response.content:
                raise ValueError("LLM returned empty response for title")
            
            logger.info(f"Title created successfully for topic: {topic}")
            return {"blog": {"title": response.content.strip()}}
            
        except ValueError as e:
            logger.error(f"Validation error in title_creation: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error in title_creation: {str(e)}")
            raise ValueError(f"Failed to generate blog title: {str(e)}")
        
    def content_generation(self, state: BlogState) -> dict:
        """
        Generate blog content based on the given topic.
        
        Args:
            state: BlogState containing topic and blog with title
            
        Returns:
            Dictionary with blog title and content
            
        Raises:
            ValueError: If required fields are missing
        """
        try:
            # Validate input
            if "topic" not in state:
                raise ValueError("Topic not found in state")
            
            topic = state.get("topic", "").strip()
            if not topic:
                raise ValueError("Topic cannot be empty")
            
            if "blog" not in state or not state["blog"]:
                raise ValueError("Blog object not found in state")
            
            if "title" not in state["blog"] or not state["blog"]["title"]:
                raise ValueError("Blog title not found in state")
            
            prompt = """
                    You are an expert blog writer.
                    Use markdown formatting for headings, subheadings, bullet points, and other relevant structures.
                    Given the topic: {topic}, generate a detailed and engaging blog content in maximum 250 words.
                    """
            
            system_message = prompt.format(topic=topic)
            response = self.llm.invoke(system_message)
            
            if not response or not response.content:
                raise ValueError("LLM returned empty response for content")
            
            logger.info(f"Content generated successfully for topic: {topic}")
            return {
                "blog": {
                    "title": state["blog"]["title"],
                    "content": response.content.strip()
                }
            }
            
        except ValueError as e:
            logger.error(f"Validation error in content_generation: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error in content_generation: {str(e)}")
            raise ValueError(f"Failed to generate blog content: {str(e)}")
    
    def translation(self, state: BlogState) -> dict:
        """
        Translate the blog content into the specified language.
        
        Args:
            state: BlogState containing blog and language
            
        Returns:
            Dictionary with translated blog
            
        Raises:
            ValueError: If required fields are missing
        """
        try:
            # Validate input
            if "blog" not in state or not state["blog"]:
                raise ValueError("Blog object not found in state")
            
            if "title" not in state["blog"] or not state["blog"]["title"]:
                raise ValueError("Blog title not found in state")
            
            if "content" not in state["blog"] or not state["blog"]["content"]:
                raise ValueError("Blog content not found in state")
            
            blog_title = state["blog"]["title"].strip()
            blog_content = state["blog"]["content"].strip()
            language = state.get("language", "Hindi").strip()
            
            if not blog_title or not blog_content:
                raise ValueError("Blog title or content cannot be empty")
            
            translation_prompt = """
                You are an expert translator.
                Translate the following blog content into {language} while preserving its meaning and original tone, style and formatting.
                Adapt cultural references appropriately.
                
                Original Blog Title: {title}
                Original Blog Content: {content}
                
                Return the translated blog with:
                - title: The translated blog title
                - content: The translated blog content in {language}
            """
            
            user_message = HumanMessage(
                content=translation_prompt.format(
                    language=language,
                    title=blog_title,
                    content=blog_content
                )
            )
            messages = [user_message]
            
            translation_blog = self.llm.with_structured_output(Blog).invoke(messages)
            
            if not translation_blog or not translation_blog.title or not translation_blog.content:
                raise ValueError("LLM returned incomplete translation")
            
            logger.info(f"Blog translated successfully to {language}")
            return {
                "blog": {
                    "title": translation_blog.title.strip(),
                    "content": translation_blog.content.strip()
                }
            }
            
        except ValueError as e:
            logger.error(f"Validation error in translation: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error in translation: {str(e)}")
            raise ValueError(f"Failed to translate blog: {str(e)}")
        
    def route(self, state: BlogState) -> dict:
        """
        Extract language from state for routing.
        
        Args:
            state: BlogState containing language
            
        Returns:
            Dictionary with language
        """
        try:
            language = state.get("language", "Hindi").strip()
            if not language:
                language = "Hindi"
            
            return {"language": language}
            
        except Exception as e:
            logger.error(f"Error in route: {str(e)}")
            return {"language": "Hindi"}
    
    def route_decision(self, state: BlogState) -> str:
        """
        Decide the translation route based on the selected language.
        
        Args:
            state: BlogState containing language
            
        Returns:
            Language string for routing
        """
        try:
            language = state.get("language", "Hindi").strip()
            
            if language == "Hindi":
                return "Hindi"
            elif language == "Marathi":
                return "Marathi"
            else:
                logger.warning(f"Unsupported language '{language}', defaulting to Hindi")
                return "Hindi"
                
        except Exception as e:
            logger.error(f"Error in route_decision: {str(e)}")
            return "Hindi"