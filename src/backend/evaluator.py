# src/backend/evaluator.py

import os
from dotenv import load_dotenv
from llama_index.core.evaluation import (
    FaithfulnessEvaluator,
    RelevancyEvaluator
)
from llama_index.core.base.response.schema import Response
from llama_index.core import Settings
from dotenv import load_dotenv

load_dotenv()


# ─────────────────────────────────────────
# Initialize Evaluators
# ─────────────────────────────────────────
def get_evaluators():
    faithfulness_evaluator = FaithfulnessEvaluator(llm=Settings.llm)
    relevancy_evaluator    = RelevancyEvaluator(llm=Settings.llm)
    return faithfulness_evaluator, relevancy_evaluator


# ─────────────────────────────────────────
# Evaluate Single Response
# ─────────────────────────────────────────

def evaluate_response(query_str: str, response) -> dict:
    faithfulness_evaluator, relevancy_evaluator = get_evaluators()

    response_text = str(response)

    # use evaluate() instead of evaluate_response()
    faith_result = faithfulness_evaluator.evaluate(
        query=query_str,
        response=response_text,
        contexts=[response_text]  # use response as its own context ✅
    )

    rel_result = relevancy_evaluator.evaluate(
        query=query_str,
        response=response_text,
        contexts=[response_text]  # use response as its own context ✅
    )

    return {
        "faithfulness" : {
            "passing" : faith_result.passing,
            "score"   : faith_result.score
        },
        "relevancy"    : {
            "passing" : rel_result.passing,
            "score"   : rel_result.score
        }
    }