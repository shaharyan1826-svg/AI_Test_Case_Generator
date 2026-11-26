"""
Machine Learning Function Intent & Complexity Classifier
Uses TF-IDF + MultinomialNB (Scikit-learn) to classify Python functions into
semantic categories for intelligent test & mock strategy selection.
"""

import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


class FunctionIntentClassifier:
    """ML classifier predicting function domain & testing strategy from AST features."""

    TRAINING_DATA = [
        ("add subtract multiply divide calculate sum total average discount tax price", "arithmetic"),
        ("compute power factorial fibonacci area perimeter ratio percentage margin", "arithmetic"),
        ("validate verify check is_valid has_permission authenticate authorize email password", "validation"),
        ("is_even is_prime check_bounds ensure_positive verify_token validate_schema", "validation"),
        ("format parse split join clean sanitize trim slugify capitalize mask extract_text", "string_ops"),
        ("reverse_string count_words replace_substring format_name encode_str decode_str", "string_ops"),
        ("find_max find_min sort_items filter_list merge_dicts group_by deduplicate flatten", "collection_ops"),
        ("search_array binary_search chunk_list map_values reduce_items get_unique", "collection_ops"),
        ("fetch_data save_file read_json write_csv send_email query_db call_api request_url", "io_external"),
        ("load_config connect_service upload_blob download_file post_webhook log_event", "io_external"),
        ("transform_record normalize_data convert_currency serialize deserialize parse_date", "data_transform"),
        ("to_dict from_json build_payload map_fields aggregate_metrics clean_dataset", "data_transform"),
    ]

    def __init__(self):
        self.pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
            ("clf", MultinomialNB(alpha=0.5))
        ])
        self._train()

    def _train(self):
        texts = [item[0] for item in self.TRAINING_DATA]
        labels = [item[1] for item in self.TRAINING_DATA]
        self.pipeline.fit(texts, labels)

    def _build_feature_text(self, func_info):
        name_tokens = re.sub(r'([a-z])([A-Z])', r'\1 \2', func_info.get('name', '')).replace('_', ' ')
        param_tokens = ' '.join(p['name'].replace('_', ' ') for p in func_info.get('params', []))
        doc_tokens = func_info.get('docstring') or ''
        call_tokens = ' '.join(func_info.get('calls', []))
        return f"{name_tokens} {param_tokens} {doc_tokens} {call_tokens}".strip()

    def predict(self, func_info):
        feature_text = self._build_feature_text(func_info)
        if not feature_text:
            return {
                "category": "general",
                "confidence": 0.50,
                "recommended_strategies": ["basic", "edge_case", "boundary"]
            }

        probs = self.pipeline.predict_proba([feature_text])[0]
        classes = self.pipeline.classes_
        best_idx = int(np.argmax(probs))
        category = str(classes[best_idx])
        confidence = round(float(probs[best_idx]), 3)

        strategy_map = {
            "arithmetic": ["basic", "boundary", "error_handling", "parametrized"],
            "validation": ["basic", "edge_case", "parametrized"],
            "string_ops": ["basic", "edge_case", "boundary", "parametrized"],
            "collection_ops": ["basic", "edge_case", "boundary"],
            "io_external": ["basic", "mock", "error_handling"],
            "data_transform": ["basic", "edge_case", "error_handling"],
        }

        return {
            "category": category,
            "confidence": confidence,
            "recommended_strategies": strategy_map.get(category, ["basic", "edge_case", "boundary"])
        }
