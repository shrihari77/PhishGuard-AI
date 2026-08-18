import os
import cv2
import numpy as np

def calculate_ssim(img1: np.ndarray, img2: np.ndarray) -> float:
    """
    Calculates the Structural Similarity Index Measure (SSIM) between two grayscale images.
    Expects single-channel grayscale images of identical dimensions (e.g. 256x256).
    """
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    
    img1 = img1.astype(np.float64)
    img2 = img2.astype(np.float64)
    
    # Kernel size 11x11, sigma 1.5
    mu1 = cv2.GaussianBlur(img1, (11, 11), 1.5)
    mu2 = cv2.GaussianBlur(img2, (11, 11), 1.5)
    
    mu1_sq = mu1 ** 2
    mu2_sq = mu2 ** 2
    mu1_mu2 = mu1 * mu2
    
    sigma1_sq = cv2.GaussianBlur(img1 ** 2, (11, 11), 1.5) - mu1_sq
    sigma2_sq = cv2.GaussianBlur(img2 ** 2, (11, 11), 1.5) - mu2_sq
    sigma12 = cv2.GaussianBlur(img1 * img2, (11, 11), 1.5) - mu1_mu2
    
    num = (2 * mu1_mu2 + c1) * (2 * sigma12 + c2)
    den = (mu1_sq + mu2_sq + c1) * (sigma1_sq + sigma2_sq + c2)
    
    ssim_map = num / den
    return float(np.mean(ssim_map))

def calculate_histogram_similarity(img1: np.ndarray, img2: np.ndarray) -> float:
    """
    Calculates the 3-channel (BGR) color histogram correlation between two images.
    """
    hist1 = cv2.calcHist([img1], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    hist2 = cv2.calcHist([img2], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    
    # Normalize histograms
    cv2.normalize(hist1, hist1, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    cv2.normalize(hist2, hist2, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    
    # Calculate correlation (1.0 = identical, -1.0 = completely opposite)
    corr = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
    # Bound between 0.0 and 1.0
    return float(max(0.0, corr))

def calculate_visual_similarity(target_path: str, reference_path: str) -> dict:
    """
    Loads target and reference screenshots, resizes them to 256x256,
    calculates SSIM and color histogram similarity, and returns a unified score.
    """
    if not target_path or not reference_path:
        return {"available": False, "reason": "Reference or target screenshot path missing."}
        
    if not os.path.exists(target_path):
        return {"available": False, "reason": f"Target screenshot file not found."}
        
    if not os.path.exists(reference_path):
        return {"available": False, "reason": f"Reference screenshot file not found."}

    try:
        # Read BGR images
        t_img = cv2.imread(target_path)
        r_img = cv2.imread(reference_path)
        
        if t_img is None or r_img is None:
            return {"available": False, "reason": "Failed to read screenshot image bytes."}
            
        # Resize to standard size for uniform comparison
        t_resized = cv2.resize(t_img, (256, 256))
        r_resized = cv2.resize(r_img, (256, 256))
        
        # Convert to Grayscale for SSIM
        t_gray = cv2.cvtColor(t_resized, cv2.COLOR_BGR2GRAY)
        r_gray = cv2.cvtColor(r_resized, cv2.COLOR_BGR2GRAY)
        
        # SSIM calculation
        ssim_val = calculate_ssim(t_gray, r_gray)
        
        # Histogram correlation
        hist_val = calculate_histogram_similarity(t_resized, r_resized)
        
        # Combined score (70% SSIM, 30% Histogram)
        combined_score = (0.70 * ssim_val) + (0.30 * hist_val)
        combined_score_100 = round(combined_score * 100, 2)
        
        # Interpretation
        if combined_score_100 >= 80.0:
            interpretation = "High visual similarity"
        elif combined_score_100 >= 50.0:
            interpretation = "Moderate visual similarity"
        else:
            interpretation = "Low visual similarity"
            
        return {
            "available": True,
            "ssim_score": round(ssim_val, 4),
            "histogram_similarity": round(hist_val, 4),

            "visual_similarity_score": combined_score_100,
            "interpretation": interpretation
        }
    except Exception as e:
        return {
            "available": False,
            "reason": f"Visual comparison runtime exception: {str(e)}"
        }
