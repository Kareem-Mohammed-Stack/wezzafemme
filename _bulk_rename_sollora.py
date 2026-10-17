"""Rename Sollora -> WezzaFamme in Shopify product titles and descriptions."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

STORE = "vusdde-xe.myshopify.com"
OLD = re.compile(r"sollora", re.IGNORECASE)
NEW = "WezzaFamme"
ROOT = Path(__file__).resolve().parent
TMP = ROOT / "_tmp_gql"


def run_graphql(query: str, variables: dict | None = None, allow_mutations: bool = False) -> dict:
    TMP.mkdir(exist_ok=True)
    query_file = TMP / "query.graphql"
    query_file.write_text(query.strip(), encoding="utf-8")

    cmd = [
        "shopify",
        "store",
        "execute",
        "--store",
        STORE,
        "--query-file",
        str(query_file),
        "--json",
    ]
    if variables:
        var_file = TMP / "variables.json"
        var_file.write_text(json.dumps(variables), encoding="utf-8")
        cmd.extend(["--variable-file", str(var_file)])
    if allow_mutations:
        cmd.append("--allow-mutations")

    result = subprocess.run(cmd, capture_output=True, text=True, check=False, shell=True)
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
        raise RuntimeError(f"GraphQL failed: {result.returncode}")

    return json.loads(result.stdout)


def replace_brand(text: str) -> str:
    if not text:
        return text
    return OLD.sub(NEW, text)


def fetch_all_products() -> list[dict]:
    products: list[dict] = []
    cursor = None
    while True:
        after = f', after: "{cursor}"' if cursor else ""
        query = f"""
        query {{
          products(first: 50{after}) {{
            pageInfo {{ hasNextPage endCursor }}
            edges {{
              node {{
                id
                title
                handle
                descriptionHtml
              }}
            }}
          }}
        }}
        """
        data = run_graphql(query)
        conn = data["products"]
        for edge in conn["edges"]:
            products.append(edge["node"])
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]
    return products


def update_product(node: dict) -> bool:
    new_ = replace_brand(node["title"])
    old_desc = node.get("descriptionHtml") or ""
    new_desc = replace_brand(old_desc)
    if new_title == node["title"] and new_desc == old_desc:
        return False

    payload: dict = {"id": node["id"], "title": new_title}
    if new_desc != old_desc:
        payload["descriptionHtml"] = new_desc

    mutation = """
    mutation productUpdate($input: ProductInput!) {
      productUpdate(input: $input) {
        product { id title }
        userErrors { field message }
      }
    }
    """
    data = run_graphql(mutation, {"input": payload}, allow_mutations=True)
    errors = data["productUpdate"]["userErrors"]
    if errors:
        print(f"ERR {node['handle']}: {errors}")
        return False
    print(f"OK  {node['handle']}")
    print(f"    {node['title']!r} -> {new_title!r}")
    return True


def main() -> None:
    products = fetch_all_products()
    sollora_products = [
        p
        for p in products
        if OLD.search(p["title"]) or OLD.search(p.get("descriptionHtml") or "")
    ]
    print(f"Found {len(sollora_products)} products with Sollora (of {len(products)} total)")
    updated = 0
    for node in sollora_products:
        if update_product(node):
            updated += 1
    print(f"Updated {updated} products")


if __name__ == "__main__":
    main()
