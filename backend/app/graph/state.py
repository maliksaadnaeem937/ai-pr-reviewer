from typing import TypedDict, Annotated


def merge_dicts(a: dict, b: dict) -> dict:
    return {**a, **b}


def add_lists(a: list, b: list) -> list:
    return a + b


class ReviewState(TypedDict):
    owner: str
    repo: str
    pr_number: int
    pull_request: dict
    changed_files: list
    pr_context: Annotated[dict, merge_dicts]
    review_plan: list
    file_reviews: Annotated[list, add_lists]
    summary: dict
