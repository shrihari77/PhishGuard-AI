import pytest
from app.core.visual.dom_similarity import calculate_dom_similarity

def test_identical_dom():
    """
    Identical HTML DOM structures must yield 100% similarity.
    """
    html1 = """
    <html>
      <body>
        <form action="/login" method="post">
          <input type="text" name="user" />
          <input type="password" name="pass" />
          <button type="submit">Submit</button>
        </form>
        <a href="https://example.com/help">Help</a>
      </body>
    </html>
    """
    
    res = calculate_dom_similarity(html1, html1)
    
    assert res["available"] is True
    assert res["score"] == 100.0
    assert len(res["matched_features"]) > 0
    assert len(res["differences"]) == 0

def test_slightly_different_dom():
    """
    DOM trees with minor elements counts variations must return a high, slightly reduced score.
    """
    html1 = "<html><body><p>Hello</p><a href='/'>Link</a><input type='text' /></body></html>"
    html2 = "<html><body><p>Hello</p><a href='/'>Link</a><a href='/about'>About</a><input type='text' /></body></html>"
    
    res = calculate_dom_similarity(html1, html2)
    
    assert res["available"] is True
    # The A count changed from 1 to 2.
    assert 50.0 < res["score"] < 100.0
    assert len(res["differences"]) > 0

def test_completely_different_dom():
    """
    Radically different DOM trees must return a low score.
    """
    html1 = "<html><body><script src='a.js'></script></body></html>"
    html2 = "<html><body><form><input type='password'/><input type='submit'/></form></body></html>"
    
    res = calculate_dom_similarity(html1, html2)
    
    assert res["available"] is True
    assert res["score"] < 40.0

def test_empty_dom():
    """
    Empty strings should be handled gracefully by returning availability errors.
    """
    res = calculate_dom_similarity("", "<html></html>")
    
    assert res["available"] is False
    assert "missing" in res["reason"].lower()
