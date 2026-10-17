import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STORE = "vusdde-xe.myshopify.com"
ONLINE = "gid://shopify/Publication/151270948941"

products = json.loads((ROOT / "products.json").read_text(encoding="utf-8"))["products"]["nodes"]
by_id = {n["id"]: n["title"] for n in products}

groups = {
    "Pet Care": {
        "handle": "pet-care",
        "description": "<p>Pet bags, feeders, grooming tools, and beds.</p>",
        "ids": [
            "gid://shopify/Product/7842413576269",
            "gid://shopify/Product/10322232180813",
            "gid://shopify/Product/10322232705101",
            "gid://shopify/Product/10322232868941",
            "gid://shopify/Product/10322233393229",
            "gid://shopify/Product/10322233557069",
            "gid://shopify/Product/10322236538957",
            "gid://shopify/Product/10322236604493",
        ],
    },
    "Home & Kitchen": {
        "handle": "home-kitchen",
        "description": "<p>Kitchen tools, storage, cleaning, and everyday home products.</p>",
        "ids": [
            "gid://shopify/Product/10322231853133",
            "gid://shopify/Product/10322232049741",
            "gid://shopify/Product/10322233065549",
            "gid://shopify/Product/10322233131085",
            "gid://shopify/Product/10322233425997",
            "gid://shopify/Product/10322233917517",
            "gid://shopify/Product/10322234179661",
            "gid://shopify/Product/10322234277965",
            "gid://shopify/Product/10322235097165",
            "gid://shopify/Product/10322235392077",
            "gid://shopify/Product/10322235949133",
            "gid://shopify/Product/10322236047437",
            "gid://shopify/Product/10322236244045",
            "gid://shopify/Product/10322236342349",
            "gid://shopify/Product/10322236407885",
            "gid://shopify/Product/10322236735565",
        ],
    },
    "Lighting": {
        "handle": "lighting",
        "description": "<p>Desk lamps, night lights, and outdoor lights.</p>",
        "ids": [
            "gid://shopify/Product/10322233491533",
            "gid://shopify/Product/10322233622605",
            "gid://shopify/Product/10322233720909",
            "gid://shopify/Product/10322234671181",
            "gid://shopify/Product/10322235031629",
            "gid://shopify/Product/10322235523149",
        ],
    },
    "Beauty & Wellness": {
        "handle": "beauty-wellness",
        "description": "<p>Hair, body, and personal care products.</p>",
        "ids": [
            "gid://shopify/Product/10322231951437",
            "gid://shopify/Product/10322232148045",
            "gid://shopify/Product/10322232311885",
            "gid://shopify/Product/10322232967245",
            "gid://shopify/Product/10322233786445",
            "gid://shopify/Product/10322233851981",
            "gid://shopify/Product/10322234015821",
            "gid://shopify/Product/10322234376269",
            "gid://shopify/Product/10322234540109",
            "gid://shopify/Product/10322234605645",
            "gid://shopify/Product/10322234736717",
            "gid://shopify/Product/10322234867789",
            "gid://shopify/Product/10322234966093",
            "gid://shopify/Product/10322235228237",
            "gid://shopify/Product/10322235457613",
            "gid://shopify/Product/10322235588685",
            "gid://shopify/Product/10322235752525",
            "gid://shopify/Product/10322235818061",
            "gid://shopify/Product/10322235883597",
            "gid://shopify/Product/10322236145741",
            "gid://shopify/Product/10322236178509",
            "gid://shopify/Product/10322236473421",
            "gid://shopify/Product/10322236833869",
            "gid://shopify/Product/10322236899405",
        ],
    },
    "Kids & Baby": {
        "handle": "kids-baby",
        "description": "<p>Toys, crafts, and baby products.</p>",
        "ids": [
            "gid://shopify/Product/10322232377421",
            "gid://shopify/Product/10322232541261",
            "gid://shopify/Product/10322232770637",
            "gid://shopify/Product/10322233196621",
            "gid://shopify/Product/10322233294925",
            "gid://shopify/Product/10322235686989",
            "gid://shopify/Product/10322236964941",
        ],
    },
    "Style & Electronics": {
        "handle": "style-electronics",
        "description": "<p>Bags, accessories, cameras, audio, and chargers.</p>",
        "ids": [
            "gid://shopify/Product/10322232279117",
            "gid://shopify/Product/10322232442957",
            "gid://shopify/Product/10322232606797",
            "gid://shopify/Product/10322234441805",
            "gid://shopify/Product/10322235162701",
            "gid://shopify/Product/10322235326541",
            "gid://shopify/Product/10322236670029",
        ],
    },
}

assigned = [pid for g in groups.values() for pid in g["ids"]]
missing = [pid for pid in by_id if pid not in assigned]
extra = [pid for pid in assigned if pid not in by_id]
dupes = [pid for pid in assigned if assigned.count(pid) > 1]
if missing or extra or dupes:
    raise SystemExit(f"missing={missing}\nextra={extra}\ndupes={set(dupes)}")


def run(query_path, variables=None, allow_mutations=True):
    cmd = [
        "shopify",
        "store",
        "execute",
        "--store",
        STORE,
        "--query-file",
        str(query_path),
        "--allow-mutations",
        "--json",
        "--output-file",
        str(ROOT / "last.json"),
    ]
    if variables is not None:
        var_path = ROOT / "vars.json"
        var_path.write_text(json.dumps(variables), encoding="utf-8")
        cmd.extend(["--variable-file", str(var_path)])
    if not allow_mutations:
        cmd.remove("--allow-mutations")
    result = subprocess.run(cmd, cwd=ROOT.parent, capture_output=True, text=True)
    data = json.loads((ROOT / "last.json").read_text(encoding="utf-8"))
    if result.returncode != 0:
        raise SystemExit(result.stderr or result.stdout or str(data))
    return data


create_q = ROOT / "collection_create.graphql"
create_q.write_text(
    """mutation Create($input: CollectionInput!) {
  collectionCreate(input: $input) {
    collection { id title handle }
    userErrors { field message }
  }
}
""",
    encoding="utf-8",
)
add_q = ROOT / "collection_add.graphql"
add_q.write_text(
    """mutation Add($id: ID!, $productIds: [ID!]!) {
  collectionAddProducts(id: $id, productIds: $productIds) {
    collection { id title productsCount { count } }
    userErrors { field message }
  }
}
""",
    encoding="utf-8",
)
unpub_q = ROOT / "unpublish.graphql"
unpub_q.write_text(
    """mutation Unpublish($id: ID!, $input: [PublicationInput!]!) {
  publishableUnpublish(id: $id, input: $input) {
    userErrors { field message }
  }
}
""",
    encoding="utf-8",
)

created = []
for title, group in groups.items():
    data = run(
        create_q,
        {
            "input": {
                "title": title,
                "handle": group["handle"],
                "descriptionHtml": group["description"],
            }
        },
    )
    payload = data["collectionCreate"]
    if payload["userErrors"]:
        raise SystemExit(f"{title}: {payload['userErrors']}")
    cid = payload["collection"]["id"]
    added = run(add_q, {"id": cid, "productIds": group["ids"]})
    add_payload = added["collectionAddProducts"]
    if add_payload["userErrors"]:
        raise SystemExit(f"add {title}: {add_payload['userErrors']}")
    unpublished = run(unpub_q, {"id": cid, "input": [{"publicationId": ONLINE}]})
    errors = unpublished["publishableUnpublish"]["userErrors"]
    created.append(
        {
            "title": title,
            "id": cid,
            "handle": payload["collection"]["handle"],
            "count": add_payload["collection"]["productsCount"]["count"],
            "unpublishErrors": errors,
        }
    )
    print(json.dumps(created[-1]))

(ROOT / "created.json").write_text(json.dumps(created, indent=2), encoding="utf-8")
