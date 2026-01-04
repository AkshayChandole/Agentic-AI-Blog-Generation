from langgraph.graph import StateGraph, START, END
from src.llms.gemini_llm import GeminiLLM
from src.nodes.blog_node import BlogNode
from src.states.blogstate import BlogState

class GraphBuilder:
    def __init__(self, llm):
        self.llm = llm
        self.graph = StateGraph(BlogState)
    
    def build_topic_graph(self):
        """
        Build a state graph for generating blog based on a given topic.
        """
        
        self.blog_node_obj = BlogNode(self.llm)
        
        # Nodes
        self.graph.add_node("title_creation", self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation", self.blog_node_obj.content_generation)
        
        # Edges
        self.graph.add_edge(START, "title_creation")
        self.graph.add_edge("title_creation", "content_generation")
        self.graph.add_edge("content_generation", END)
        return self.graph
    
    def build_language_graph(self):
        """
        Build a state graph for generating blog based on a given topic and language.
        """
        
        self.blog_node_obj = BlogNode(self.llm)
        
        # Nodes
        self.graph.add_node("title_creation", self.blog_node_obj.title_creation)
        self.graph.add_node("content_generation", self.blog_node_obj.content_generation)
        self.graph.add_node("hindi_translation", lambda state: self.blog_node_obj.translation({**state, "language": "Hindi"}))
        self.graph.add_node("marathi_translation", lambda state: self.blog_node_obj.translation({**state, "language": "Marathi"}))
        self.graph.add_node("route", self.blog_node_obj.route)
        
        # Edges
        self.graph.add_edge(START, "title_creation")
        self.graph.add_edge("title_creation", "content_generation")
        self.graph.add_edge("content_generation", "route")
        self.graph.add_conditional_edges(
            "route", 
            self.blog_node_obj.route_decision, 
            {
                "Hindi": "hindi_translation",
                "Marathi": "marathi_translation"
            }
        )
        self.graph.add_edge("hindi_translation", END)
        self.graph.add_edge("marathi_translation", END)
        return self.graph
    
    def setup_graph(self, usecase: str):
        if usecase == "topic":
            self.build_topic_graph()
        elif usecase == "language":
            self.build_language_graph()
        return self.graph.compile()
    
# For langsmith langgraph studio
llm = GeminiLLM().get_llm()
graph_builder = GraphBuilder(llm)
graph = graph_builder.setup_graph(usecase="topic")