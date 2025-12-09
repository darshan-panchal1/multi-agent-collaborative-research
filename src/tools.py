import arxiv
import time
import logging
from typing import Annotated

# Configure logger
logger = logging.getLogger(__name__)

# AutoGen v0.4 Tool Definition
# Tools are now defined as regular Python functions with type annotations
# The Annotated type provides descriptions for parameters

def search_arxiv(
    query: Annotated[str, "The search query for arXiv papers (e.g., 'large language models')"],
    max_results: Annotated[int, "Maximum number of papers to retrieve"] = 2
) -> str:
    """
    Search arXiv for academic papers and return formatted summaries.
    
    This tool searches the arXiv database for papers matching the query.
    It returns paper titles, authors, publication dates, and abstracts.
    
    Args:
        query: Search string for finding papers
        max_results: Number of papers to retrieve (default: 5)
        
    Returns:
        Formatted string containing paper information or error message
    """
    logger.info(f"Executing arXiv search for: '{query}' (max_results={max_results})")
    
    try:
        # Rate limiting: Be polite to arXiv API and manage Groq tokens
        time.sleep(3)  # Increased delay to help with rate limits
        
        # Initialize arXiv client
        client = arxiv.Client()
        
        # Create search query
        # Sort by relevance to get most applicable papers first
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance
        )
        
        # Collect results
        papers_found = []
        
        for result in client.results(search):
            # Extract author names
            authors = ", ".join([author.name for author in result.authors[:3]])
            if len(result.authors) > 3:
                authors += f" et al. ({len(result.authors)} total)"
            
            # Format paper information (truncate abstract to save tokens)
            paper_info = (
                f"Title: {result.title}\n"
                f"Authors: {authors}\n"
                f"Published: {result.published.strftime('%Y-%m-%d')}\n"
                f"arXiv ID: {result.entry_id.split('/')[-1]}\n"
                f"Abstract: {result.summary[:300]}{'...' if len(result.summary) > 300 else ''}\n"
                f"{'-' * 60}\n"
            )
            papers_found.append(paper_info)
        
        # Check if any results found
        if not papers_found:
            return (
                f"No papers found for query: '{query}'\n"
                f"Try:\n"
                f"- Broadening your search terms\n"
                f"- Using different keywords\n"
                f"- Checking spelling"
            )
        
        # Format final output
        header = (
            f"Found {len(papers_found)} paper(s) for: '{query}'\n"
            f"{'=' * 60}\n\n"
        )
        
        return header + "\n".join(papers_found)
        
    except Exception as e:
        error_msg = f"Error searching arXiv: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg

# Create tool object for AutoGen v0.4
# In v0.4, we can pass the function directly to agents
search_arxiv_tool = search_arxiv