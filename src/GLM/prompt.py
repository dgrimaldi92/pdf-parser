from typing import Literal


def prompt(first_node: str, side: Literal["LEFT", "RIGHT"]) -> str:
    start_side = side
    traversal = "RIGHT→LEFT" if side == "RIGHT" else "LEFT→RIGHT"
    return f"""
Convert the attached mind map into Markdown.

Rules:
    1) Collect all elements inside black boxes, **they should be the nodes**.
        **Nodes should be unique**, they should appear just once in the output.
    2) Use heading levels only; every line must start with at least one '#'.
        - Root (central box): '#'
        - First-level children: '##'
        - Second-level children: '###'
        - Third-level children: '####'
        - Fourth-level children: '#####'
        - and so on
    3) Infer hierarchy strictly from connecting lines (parent → child).
    4) Preserve node text verbatim; do not invent, reorder within branches, or omit nodes.
    5) Sibling ordering around the center:
        Start with the branch labeled "{first_node}" located on the {start_side}.
        Then list remaining top-level branches in {traversal} order around the center.
    6) Output only the Markdown, with no commentary or code fences.

Now generate the Markdown:
"""
