from langgraph.graph import StateGraph, END, START
from .state import ReviewState
from .nodes import (
    fetch_pr_meta,
    fetch_pr_files,
    fetch_pr_reviews,
    fetch_pr_commits,
    understand_pr,
    create_plan,
    dispatch_reviews,
    review_single_file,
    summarize,
    post_review,
)

builder = StateGraph(ReviewState)

builder.add_node("fetch_pr_meta", fetch_pr_meta)
builder.add_node("fetch_pr_files", fetch_pr_files)
builder.add_node("fetch_pr_reviews", fetch_pr_reviews)
builder.add_node("fetch_pr_commits", fetch_pr_commits)
builder.add_node("understand_pr", understand_pr)
builder.add_node("create_plan", create_plan)
builder.add_node("review_single_file", review_single_file)
builder.add_node("summarize", summarize)
builder.add_node("post_review", post_review)

builder.add_edge(START, "fetch_pr_meta")
builder.add_edge(START, "fetch_pr_files")
builder.add_edge(START, "fetch_pr_reviews")
builder.add_edge(START, "fetch_pr_commits")

builder.add_edge("fetch_pr_meta", "understand_pr")
builder.add_edge("fetch_pr_files", "understand_pr")
builder.add_edge("fetch_pr_reviews", "understand_pr")
builder.add_edge("fetch_pr_commits", "understand_pr")

builder.add_edge("understand_pr", "create_plan")
builder.add_conditional_edges("create_plan", dispatch_reviews, ["review_single_file"])
builder.add_edge("review_single_file", "summarize")
builder.add_edge("summarize", "post_review")
builder.add_edge("post_review", END)

graph = builder.compile()
