import json
import re
import os
from typing import Dict, List, Optional
from datetime import datetime

class PakistanLawAgent:
    def __init__(self, data_directory: str = "parsed_documents"):
        self.documents = {}
        self.metadata = {}
        self.load_all_documents(data_directory)
        
    def load_all_documents(self, data_directory: str):
        """Load all parsed legal documents from directory"""
        if not os.path.exists(data_directory):
            print(f"Directory {data_directory} not found.")
            return
        
        json_files = [f for f in os.listdir(data_directory) if f.endswith('.json')]
        
        for json_file in json_files:
            try:
                file_path = os.path.join(data_directory, json_file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                metadata = data.get('metadata', {})
                doc_name = metadata.get('document_name', json_file.replace('_parsed.json', ''))
                
                document_sections = {}
                for key, value in data.items():
                    if key != 'metadata':
                        document_sections[key] = value
                
                self.documents[doc_name] = document_sections
                self.metadata[doc_name] = metadata
                
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
    
    def search_documents(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search across all documents for the query"""
        results = []
        query_lower = query.lower()
        
        for doc_name, sections in self.documents.items():
            for section_key, content in sections.items():
                content_lower = content.lower()
                score = 0
                
                # Calculate relevance score
                if query_lower in content_lower:
                    score += content_lower.count(query_lower) * 10
                
                if query_lower in section_key.lower():
                    score += 50
                
                # Check for individual words
                for word in query_lower.split():
                    if len(word) > 3:  # Only consider words longer than 3 characters
                        if word in content_lower:
                            score += content_lower.count(word) * 5
                
                if score > 0:
                    results.append({
                        'document': doc_name,
                        'section': section_key,
                        'content': content,
                        'score': score,
                        'excerpt': self._get_excerpt(content, query_lower)
                    })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:max_results]
    
    def _get_excerpt(self, content: str, query: str, context_words: int = 30) -> str:
        """Get relevant excerpt around the query"""
        words = content.split()
        query_words = query.split()
        
        for i in range(len(words) - len(query_words) + 1):
            if ' '.join(words[i:i+len(query_words)]).lower() == query.lower():
                start = max(0, i - context_words)
                end = min(len(words), i + len(query_words) + context_words)
                excerpt = ' '.join(words[start:end])
                return excerpt + "..." if end < len(words) else excerpt
        
        # Fallback: find any matching word
        for i, word in enumerate(words):
            if any(q_word in word.lower() for q_word in query.split() if len(q_word) > 3):
                start = max(0, i - context_words)
                end = min(len(words), i + context_words)
                excerpt = ' '.join(words[start:end])
                return excerpt + "..." if end < len(words) else excerpt
        
        return ' '.join(words[:context_words*2]) + "..."
    
    def analyze_query(self, query: str) -> Dict:
        """Analyze any legal query"""
        results = self.search_documents(query, max_results=8)
        
        response = {
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'results': results,
            'analysis': self._generate_analysis(query, results),
            'recommendations': self._generate_recommendations(results)
        }
        
        return response
    
    def _generate_analysis(self, query: str, results: List[Dict]) -> str:
        """Generate analysis based on search results"""
        if not results:
            return "No specific legal provisions found for your query. The query may be too specific or the relevant laws might not be in the imported documents."
        
        analysis = f"Based on your query about '{query}', I found relevant legal provisions:\n\n"
        
        # Group by document
        doc_groups = {}
        for result in results:
            doc = result['document']
            if doc not in doc_groups:
                doc_groups[doc] = []
            doc_groups[doc].append(result)
        
        for doc_name, doc_results in doc_groups.items():
            analysis += f"📚 **{doc_name}**:\n"
            for result in doc_results:
                analysis += f"   • {result['section']} (relevance: {result['score']}/100)\n"
            analysis += "\n"
        
        analysis += "**Legal Interpretation**:\n"
        analysis += "The provisions found address various aspects of your query. For precise legal advice, "
        analysis += "consider the context and specific circumstances of your case.\n\n"
        
        return analysis
    
    def _generate_recommendations(self, results: List[Dict]) -> List[str]:
        """Generate recommendations based on results"""
        recommendations = []
        
        if results:
            recommendations.append("Review the cited sections for detailed legal provisions")
            recommendations.append("Consider consulting multiple related sections for comprehensive understanding")
        
        recommendations.append("Document all relevant facts and evidence related to your case")
        recommendations.append("Seek professional legal advice for specific application to your situation")
        recommendations.append("Check for any recent amendments or case law interpretations")
        
        return recommendations
    
    def get_specific_section(self, section_name: str, document_name: str = None) -> Optional[Dict]:
        """Get specific section by name"""
        target_docs = [document_name] if document_name else self.documents.keys()
        
        for doc in target_docs:
            if doc in self.documents and section_name in self.documents[doc]:
                return {
                    'document': doc,
                    'section': section_name,
                    'content': self.documents[doc][section_name]
                }
        return None

# Singleton instance for Streamlit
law_agent = None

def get_law_agent():
    """Get or create law agent instance"""
    global law_agent
    if law_agent is None:
        law_agent = PakistanLawAgent("parsed_documents")
    return law_agent