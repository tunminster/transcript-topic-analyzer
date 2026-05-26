from bertopic import BERTopic
from sklearn.feature_extraction.text import CountVectorizer
from hdbscan import HDBSCAN


class TopicAnalyzer:
    def __init__(self):
        vectorizer_model = CountVectorizer(
            stop_words="english",
            ngram_range=(1, 3),
            min_df=2
        )

        hdbscan_model = HDBSCAN(
            min_cluster_size=5,
            min_samples=2,
            metric="euclidean",
            cluster_selection_method="eom",
            prediction_data=True
        )

        self.model = BERTopic(
            vectorizer_model=vectorizer_model,
            hdbscan_model=hdbscan_model,
            calculate_probabilities=True,
            verbose=True
        )

    def fit(self, docs, embeddings):
        topics, probs = self.model.fit_transform(
            docs,
            embeddings
        )
        return topics, probs

    def get_topic_info(self):
        return self.model.get_topic_info()

    def get_topic(self, topic_id):
        return self.model.get_topic(topic_id)