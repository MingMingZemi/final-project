import torch
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer, util

load_dotenv()

class LocalModel:
    def __init__(self, model_name: str):
        # Initialize sentence transformer model with GPU acceleration if available
        """Initialize the local model with the specified model name."""
        self.model_name = model_name
        self.embedding_model = SentenceTransformer(model_name)
        self.THRESHOLD = 0.6
        print(f"Local model {model_name} initialized.")
        if torch.cuda.is_available():
            print("Using GPU for embedding model.")
            self.embedding_model.to("cuda")

    def embed_text(self, texts):
        # Convert text into numerical vector embeddings using SentenceTransformer model
        """Embed the given text using the SentenceTransformer model."""
        return self.embedding_model.encode(list(texts), convert_to_tensor=True, normalize_embeddings=True)

    def mean_embedding(self, texts):
        # Calculate average embedding vector from multiple text inputs for aggregate representation
        """Calculate the mean of a list of embeddings."""
        embeddings = self.embed_text(texts)
        return embeddings.mean(dim=0) if embeddings is not None else None

    def semantic_similarity(self, text1, text2):
        # Compute cosine similarity score between two text embeddings to measure semantic closeness
        """Calculate the semantic similarity between two texts."""
        e1, e2 = self.embed_text([text1, text2])
        return float(util.pytorch_cos_sim(e1, e2).item())

    def cos_similarity(self, text1, text2):
        # Calculate cosine similarity between mean embeddings of two text collections
        e1 = self.mean_embedding(text1)
        e2 = self.mean_embedding(text2)
        return float(util.pytorch_cos_sim(e1, e2).item())

    def check_synonyms(self, text1, text2, threshold=0.6):
        # Determine if two texts are semantically equivalent using similarity threshold
        """Check if two texts are synonyms using semantic similarity."""
        return self.semantic_similarity(text1, text2) > threshold

    def jaccard_similarity(self, list1, list2):
        # Calculate Jaccard similarity with semantic matching for skill comparison between lists
        """Calculate Jaccard similarity between two sets of skills."""
        # Find semantically matched items between lists using synonym detection
        matched_list1 = set()
        matched_list2 = set()
        for item1 in list1:
            for item2 in list2:
                if self.check_synonyms(item1, item2, self.THRESHOLD):
                    matched_list1.add(item1)
                    matched_list2.add(item2)
                    print(f"Matched '{item1}' with '{item2}'")
        # Calculate Jaccard index: intersection over union of matched items
        intersection = max(len(matched_list1), len(matched_list2))
        union = len(list1) + len(list2) - intersection
        return intersection / union if union > 0 else 0.0

    def skill_similarity(self, list1, list2):
        # Calculate percentage of skills in list2 that have semantic matches in list1
        hits = 0
        for item2 in list2:
            if any(self.semantic_similarity(item2, item1) > self.THRESHOLD for item1 in list1):
                hits += 1
        return hits / len(list2) if list2 else 0.0

    def fitting_score(self, list1, list2):
        # Compute weighted combination of similarity metrics for comprehensive skill matching assessment
        cos_score = self.cos_similarity(list1, list2)
        jaccard_score = self.jaccard_similarity(list1, list2)
        skill_score = self.skill_similarity(list1, list2)
        print(f"Cosine Similarity: {cos_score:.2f}, Jaccard Similarity: {jaccard_score:.2f}, Skill Similarity: {skill_score:.2f}")
        # Weighted average: 50% cosine, 20% jaccard, 30% skill similarity
        return 0.5 * cos_score + 0.2 * jaccard_score + 0.3 * skill_score