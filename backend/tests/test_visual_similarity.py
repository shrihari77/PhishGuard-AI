import os
import pytest
import tempfile
from PIL import Image
from app.core.visual.similarity import calculate_visual_similarity

@pytest.fixture
def temp_images():
    """
    Creates temporary dummy images for testing similarity metrics.
    """
    temp_dir = tempfile.mkdtemp()
    
    img1_path = os.path.join(temp_dir, "img1.png")
    img2_path = os.path.join(temp_dir, "img2.png")
    img3_path = os.path.join(temp_dir, "img3.png")
    img4_path = os.path.join(temp_dir, "img4.png")
    
    # 1. Identical color and size
    Image.new("RGB", (100, 100), color="red").save(img1_path)
    Image.new("RGB", (100, 100), color="red").save(img2_path)
    
    # 2. Different color, same size
    Image.new("RGB", (100, 100), color="blue").save(img3_path)
    
    # 3. Same color, different size (resizing verification)
    Image.new("RGB", (200, 200), color="red").save(img4_path)
    
    yield {
        "img1": img1_path,
        "img2": img2_path,
        "img3": img3_path,
        "img4": img4_path,
        "dir": temp_dir
    }
    
    # Cleanup files
    for p in (img1_path, img2_path, img3_path, img4_path):
        if os.path.exists(p):
            os.remove(p)
    os.rmdir(temp_dir)

def test_identical_images(temp_images):
    """
    Identical images must yield high similarity score (approx 100%).
    """
    res = calculate_visual_similarity(temp_images["img1"], temp_images["img2"])
    
    assert res["available"] is True
    assert res["visual_similarity_score"] >= 95.0
    assert "High" in res["interpretation"]

def test_different_images(temp_images):
    """
    Visually different color images should yield a lower score.
    """
    res = calculate_visual_similarity(temp_images["img1"], temp_images["img3"])
    
    assert res["available"] is True
    assert res["visual_similarity_score"] < 50.0

def test_resized_images(temp_images):
    """
    Image resizing must operate correctly and preserve structural similarities.
    """
    res = calculate_visual_similarity(temp_images["img1"], temp_images["img4"])
    
    assert res["available"] is True
    assert res["visual_similarity_score"] >= 90.0

def test_missing_files():
    """
    Missing image files must fail gracefully without crashing.
    """
    res = calculate_visual_similarity("non_existent_1.png", "non_existent_2.png")
    
    assert res["available"] is False
    assert "not found" in res["reason"].lower()

def test_invalid_image_files(temp_images):
    """
    Corrupted or non-image text files must return a clear error.
    """
    bad_file = os.path.join(temp_images["dir"], "bad.png")
    with open(bad_file, "w") as f:
        f.write("not an image")
        
    res = calculate_visual_similarity(temp_images["img1"], bad_file)
    
    assert res["available"] is False
    assert "failed to read" in res["reason"].lower() or "runtime" in res["reason"].lower()
    
    os.remove(bad_file)
