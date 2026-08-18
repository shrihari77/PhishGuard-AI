import sys
from bs4 import BeautifulSoup

def extract_dom_features(html_content: str) -> dict:
    """
    Parses HTML content using BeautifulSoup and extracts structural DOM features
    such as tag frequencies, forms, scripts, inputs, and maximum nesting depth.
    """
    if not html_content:
        return {}

    try:
        # Increase recursion limit for deep parsing of DOM trees
        sys.setrecursionlimit(5000)
        soup = BeautifulSoup(html_content, "html.parser")
    except Exception:
        return {}

    # Element counts
    forms = len(soup.find_all("form"))
    inputs = len(soup.find_all("input"))
    buttons = len(soup.find_all("button"))
    links = len(soup.find_all("a"))
    images = len(soup.find_all("img"))
    iframes = len(soup.find_all("iframe"))
    scripts = len(soup.find_all("script"))

    # Credential field counts
    password_fields = len(soup.find_all("input", {"type": "password"}))
    text_inputs = len(soup.find_all("input", {"type": ["text", "email", "tel"]}))

    # Get maximum nesting depth of the tree
    def get_depth(element, current_depth=1):
        if not element:
            return current_depth
        children = [c for c in element.children if hasattr(c, "name") and c.name]
        if not children:
            return current_depth
        return max(get_depth(c, current_depth + 1) for c in children)

    dom_depth = get_depth(soup.find("html") or soup)

    # General tag statistics
    tag_counts = {}
    for tag in soup.find_all():
        if tag.name:
            tag_counts[tag.name] = tag_counts.get(tag.name, 0) + 1

    return {
        "forms": forms,
        "inputs": inputs,
        "buttons": buttons,
        "links": links,
        "images": images,
        "iframes": iframes,
        "scripts": scripts,
        "dom_depth": dom_depth,
        "password_fields": password_fields,
        "text_inputs": text_inputs,
        "tag_counts": tag_counts
    }

def calculate_dom_similarity(target_html: str, reference_html: str) -> dict:
    """
    Computes a deterministic similarity score (0.0 - 100.0) between target and 
    reference website HTML codes by analyzing structural layout features.
    """
    if not target_html or not reference_html:
        return {
            "available": False,
            "reason": "Missing target or reference HTML code for comparison."
        }

    t_feats = extract_dom_features(target_html)
    r_feats = extract_dom_features(reference_html)

    if not t_feats or not r_feats:
        return {
            "available": False,
            "reason": "HTML parsing resulted in empty DOM feature trees."
        }

    # Core structural metric comparison keys
    compare_keys = [
        "forms",
        "inputs",
        "buttons",
        "links",
        "images",
        "iframes",
        "scripts",
        "dom_depth",
        "password_fields",
        "text_inputs"
    ]

    total_diff = 0
    total_max = 0

    matched_features = []
    differences = []

    for key in compare_keys:
        t_val = t_feats.get(key, 0)
        r_val = r_feats.get(key, 0)
        
        # Zero inflation bypass: ignore features which are zero on both DOM trees
        if t_val == 0 and r_val == 0:
            continue
            
        diff = abs(t_val - r_val)
        mx = max(t_val, r_val)
        
        total_diff += diff
        total_max += mx

        # Record match reasons for explainability logs
        if diff == 0:
            matched_features.append(f"Identical tag count for '{key}' ({t_val})")
        else:
            differences.append(f"Mismatched tag count for '{key}' (Target: {t_val}, Reference: {r_val})")

    # Compute a normalized similarity percentage
    if total_max == 0:
        score_100 = 100.0
    else:
        score = 1.0 - (total_diff / total_max)
        score_100 = round(score * 100, 2)


    return {
        "available": True,
        "score": score_100,
        "matched_features": matched_features,
        "differences": differences
    }
