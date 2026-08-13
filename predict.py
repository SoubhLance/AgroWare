#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
predict.py

A command-line script to classify crop leaf diseases using a fine-tuned EfficientNet-B0 model.
Supports loading local image files or downloading images directly from a URL.

Example usage:
    python predict.py --image path/to/leaf.jpg
    python predict.py --image https://example.com/leaf.jpg --checkpoint model_output/efficientnetb0_pt/best_final.pt
"""

import os
import sys
import json
import warnings
import io
import requests
import tempfile
import argparse
from urllib.parse import urlparse
from typing import List, Tuple, Any

import torch
import torch.nn as nn
from torchvision import transforms
import torchvision.models as models
from PIL import Image

# Ensure stdout/stderr supports UTF-8 on Windows environments
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
if hasattr(sys.stderr, 'reconfigure'):
    try:
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Hardcoded class list used during training
CLASS_NAMES = [
    "Corn_Blight", "Corn_Common_Rust", "Corn_Gray_Leaf_Spot", "Corn_Healthy",
    "Paddy_Bacterial_Leaf_Blight", "Paddy_Bacterial_Leaf_Streak", "Paddy_Bacterial_Panicle_Blight",
    "Paddy_Blast", "Paddy_Brown_Spot", "Paddy_Dead_Heart", "Paddy_Downy_Mildew",
    "Paddy_Healthy", "Paddy_Hispa", "Paddy_Tungro",
    "Potato_Early_Blight", "Potato_Healthy", "Potato_Late_Blight",
    "Tomato_Healthy", "Tomato_Mosaic_Virus", "Tomato_Spider_Mites", "Tomato_Target_Spot",
    "Tomato_Yellow_Leaf_Curl_Virus",
    "Wheat_Healthy", "Wheat_Septoria", "Wheat_Stripe_Rust",
]


def load_class_names(json_path: str = "data_output/class_labels.json") -> List[str]:
    """
    Loads class names from a JSON file.
    If the file doesn't exist, falls back to the hardcoded CLASS_NAMES list.
    Warns if the loaded list differs from the hardcoded list.

    Args:
        json_path: Path to the JSON file containing class_names.

    Returns:
        A list of class name strings.
    """
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            loaded_classes = data.get("class_names", [])
            if loaded_classes:
                if loaded_classes != CLASS_NAMES:
                    warnings.warn(
                        f"Warning: The class names in '{json_path}' do not match the hardcoded CLASS_NAMES list.\n"
                        f"Hardcoded list ({len(CLASS_NAMES)}): {CLASS_NAMES}\n"
                        f"Loaded list ({len(loaded_classes)}): {loaded_classes}",
                        UserWarning
                    )
                return loaded_classes
        except Exception as e:
            warnings.warn(f"Warning: Failed to load class names from {json_path}: {e}. Using hardcoded list.", UserWarning)
    else:
        # Standard warning if labels file doesn't exist
        warnings.warn(f"Warning: Class labels file not found at '{json_path}'. Using hardcoded list.", UserWarning)
    
    return CLASS_NAMES


def detect_arch_from_path(checkpoint_path: str) -> str:
    """
    Attempts to detect the model architecture from the checkpoint file path.
    Defaults to 'efficientnetb0' if no match is found.
    """
    path_lower = checkpoint_path.lower()
    if "densenet" in path_lower:
        return "densenet121"
    elif "mobilenet" in path_lower:
        return "mobilenetv2"
    elif "resnet" in path_lower:
        return "resnet50"
    elif "efficientnet" in path_lower:
        return "efficientnetb0"
    return "efficientnetb0"


def build_model(arch: str = "efficientnetb0", num_classes: int = 25) -> nn.Module:
    """
    Builds the target model architecture with the appropriate custom classifier head.

    Args:
        arch: Model architecture name ('efficientnetb0', 'densenet121', 'mobilenetv2', 'resnet50').
        num_classes: The number of outputs in the final classifier layer.

    Returns:
        The instantiated PyTorch model.
    """
    # Avoid SSL cert-chain issues when downloading pretrained weights on some environments
    import ssl
    ssl._create_default_https_context = ssl._create_unverified_context

    arch = arch.lower().strip()

    if "efficientnet" in arch:
        try:
            weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
            base_model = models.efficientnet_b0(weights=weights)
        except AttributeError:
            base_model = models.efficientnet_b0(pretrained=True)
            
        in_features = base_model.classifier[1].in_features  # 1280
        base_model.classifier = nn.Sequential(
            nn.BatchNorm1d(in_features),
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.4),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes),
        )
        return base_model

    elif "densenet" in arch:
        try:
            weights = models.DenseNet121_Weights.IMAGENET1K_V1
            base_model = models.densenet121(weights=weights)
        except AttributeError:
            base_model = models.densenet121(pretrained=True)
            
        in_features = base_model.classifier.in_features  # 1024
        base_model.classifier = nn.Sequential(
            nn.BatchNorm1d(in_features),
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.4),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes),
        )
        return base_model

    elif "mobilenet" in arch:
        try:
            weights = models.MobileNet_V2_Weights.IMAGENET1K_V2
            base_model = models.mobilenet_v2(weights=weights)
        except AttributeError:
            base_model = models.mobilenet_v2(pretrained=True)
            
        in_features = base_model.last_channel  # 1280
        base_model.classifier = nn.Sequential(
            nn.BatchNorm1d(in_features),
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.4),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes),
        )
        return base_model

    elif "resnet" in arch:
        try:
            weights = models.ResNet50_Weights.IMAGENET1K_V2
            base_model = models.resnet50(weights=weights)
        except AttributeError:
            base_model = models.resnet50(pretrained=True)
            
        in_features = base_model.fc.in_features  # 2048
        base_model.fc = nn.Sequential(
            nn.BatchNorm1d(in_features),
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.4),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes),
        )
        return base_model

    else:
        raise ValueError(
            f"Unsupported architecture: '{arch}'. "
            f"Supported options: 'efficientnetb0', 'densenet121', 'mobilenetv2', 'resnet50'"
        )


def load_model(checkpoint_path: str, device: torch.device, num_classes: int = 25, arch: str = "efficientnetb0") -> nn.Module:
    """
    Loads the model weights from the checkpoint path defensively.
    Tries:
      1. Loading raw state_dict.
      2. Extracting state_dict from common wrapper keys (e.g. 'model_state_dict').
      3. Loading the checkpoint as a full pickled model object.

    Args:
        checkpoint_path: Path to the checkpoint file (.pt).
        device: PyTorch device (cuda or cpu).
        num_classes: Number of classes in the classifier head.
        arch: The architecture type of the model if building it from scratch.

    Returns:
        Loaded and evaluated PyTorch model.
    """
    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint file not found: {checkpoint_path}")
        
    print(f"Loading checkpoint from: {checkpoint_path}")
    
    try:
        checkpoint = torch.load(checkpoint_path, map_location=device)
    except Exception as e:
        raise RuntimeError(f"Failed to load checkpoint file at '{checkpoint_path}': {e}")

    # Case 1: Full model object pickled directly
    if isinstance(checkpoint, nn.Module):
        print("Detected full model object. Loading directly.")
        model = checkpoint
        model.to(device)
        model.eval()
        return model

    # Case 2: Dictionary (either state_dict or wrapper dict)
    if isinstance(checkpoint, dict):
        model = build_model(arch, num_classes)
        
        # Try extracting from common wrapper keys
        state_dict = None
        wrapper_keys = ['model_state_dict', 'state_dict', 'model', 'model_state']
        for key in wrapper_keys:
            if key in checkpoint:
                print(f"Detected wrapper dictionary. Loading state_dict from key '{key}'.")
                state_dict = checkpoint[key]
                break
                
        if state_dict is None:
            print("Detected raw state_dict.")
            state_dict = checkpoint
            
        # Try loading state_dict
        try:
            model.load_state_dict(state_dict)
        except Exception as e:
            error_msg = str(e)
            print(f"Strict state_dict loading failed. Attempting cleanup of 'module.' prefix...")
            
            # Check for common module prefix (DataParallel)
            new_state_dict = {}
            has_module_prefix = False
            for k, v in state_dict.items():
                if k.startswith("module."):
                    new_state_dict[k[7:]] = v
                    has_module_prefix = True
                else:
                    new_state_dict[k] = v
                    
            if has_module_prefix:
                try:
                    model.load_state_dict(new_state_dict)
                    print("Successfully loaded state_dict after stripping 'module.' prefix.")
                    model.to(device)
                    model.eval()
                    return model
                except Exception as retry_err:
                    error_msg += f"\nAfter stripping 'module.' prefix: {retry_err}"
            
            raise RuntimeError(
                f"Failed to load state_dict into the model architecture.\n"
                f"This usually means the checkpoint was trained on a different model class or classifier shape.\n"
                f"Error details: {error_msg}"
            )
            
        model.to(device)
        model.eval()
        return model

    raise TypeError(f"Unsupported checkpoint object type: {type(checkpoint)}")


def load_image(image_path_or_url: str) -> Image.Image:
    """
    Loads an image from a local file path or downloads it from a URL.
    Tries direct in-memory download, falling back to temp file write if download fails.

    Args:
        image_path_or_url: Path or URL to the image file.

    Returns:
        A loaded PIL Image object.
    """
    # Check if input is a URL
    parsed = urlparse(image_path_or_url)
    is_url = bool(parsed.scheme and parsed.netloc) or image_path_or_url.startswith(("http://", "https://"))
    
    if is_url:
        print(f"Downloading image from URL: {image_path_or_url}")
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AgroWare-Inference/1.0"}
        try:
            response = requests.get(image_path_or_url, headers=headers, timeout=15)
            response.raise_for_status()
            image_bytes = io.BytesIO(response.content)
            img = Image.open(image_bytes)
            img.load()  # Force load data into memory
            return img
        except Exception as e:
            print(f"Direct in-memory download failed ({e}). Retrying via temporary file...")
            # Fallback to downloading to a temporary file
            try:
                response = requests.get(image_path_or_url, headers=headers, timeout=15, stream=True)
                response.raise_for_status()
                with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            temp_file.write(chunk)
                    temp_path = temp_file.name
                
                try:
                    img = Image.open(temp_path)
                    img.load()
                    return img
                finally:
                    # Cleanup temporary file
                    try:
                        os.unlink(temp_path)
                    except:
                        pass
            except Exception as retry_err:
                raise RuntimeError(
                    f"Failed to fetch image from URL: {image_path_or_url}.\n"
                    f"Direct download error: {e}\n"
                    f"Temp file retry error: {retry_err}"
                )
    else:
        # Local file path
        if not os.path.exists(image_path_or_url):
            raise FileNotFoundError(f"Local image file not found: {image_path_or_url}")
        try:
            img = Image.open(image_path_or_url)
            img.load()
            return img
        except Exception as e:
            raise RuntimeError(f"Failed to read local image at '{image_path_or_url}': {e}")


def preprocess_image(image: Image.Image) -> torch.Tensor:
    """
    Converts a PIL image to RGB, resizes to 224x224, converts to PyTorch tensor,
    and normalizes with ImageNet standard mean and standard deviation.

    Args:
        image: A PIL Image object.

    Returns:
        A preprocessed float tensor of shape (1, 3, 224, 224).
    """
    if image.mode != "RGB":
        image = image.convert("RGB")
        
    preprocess = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    tensor = preprocess(image)
    return tensor.unsqueeze(0)  # Add batch dimension


def predict_image(
    model: nn.Module,
    image: Image.Image,
    class_names: List[str],
    device: torch.device
) -> Tuple[str, float, List[Tuple[str, float]]]:
    """
    Performs inference on a PIL image using the loaded model.

    Args:
        model: Loaded PyTorch classification model.
        image: Loaded PIL Image.
        class_names: List of class label strings.
        device: Target hardware device (cpu/cuda).

    Returns:
        A tuple of:
          - Top-1 predicted class name.
          - Top-1 prediction confidence (float, 0 to 1).
          - List of top-3 alternative classes with their confidence scores: [(class_name, confidence), ...].
    """
    tensor = preprocess_image(image).to(device)
    
    with torch.no_grad():
        logits = model(tensor)
        probabilities = torch.softmax(logits, dim=1)[0]
        
    # Get top 3 predictions
    top3_prob, top3_indices = torch.topk(probabilities, k=3)
    
    top3_preds = []
    for i in range(3):
        idx = top3_indices[i].item()
        conf = top3_prob[i].item()
        top3_preds.append((class_names[idx], conf))
        
    top1_class = top3_preds[0][0]
    top1_conf = top3_preds[0][1]
    
    return top1_class, top1_conf, top3_preds


def main():
    parser = argparse.ArgumentParser(description="Classify crop diseases from a leaf image.")
    parser.add_argument(
        "--image",
        required=True,
        help="Path or URL to the leaf image to classify."
    )
    parser.add_argument(
        "--checkpoint",
        default="model_output/efficientnetb0_pt/best_final.pt",
        help="Path to the model checkpoint (defaults to model_output/efficientnetb0_pt/best_final.pt)."
    )
    parser.add_argument(
        "--class-labels",
        default="data_output/class_labels.json",
        help="Path to the class labels JSON file (defaults to data_output/class_labels.json)."
    )
    parser.add_argument(
        "--arch",
        default="auto",
        choices=["auto", "efficientnetb0", "densenet121", "mobilenetv2", "resnet50"],
        help="Model architecture type. If 'auto', detects from checkpoint path (defaults to 'auto')."
    )
    
    args = parser.parse_args()
    
    # Select Device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Auto-detect architecture if requested
    arch = args.arch
    if arch == "auto":
        arch = detect_arch_from_path(args.checkpoint)
        print(f"Auto-detected model architecture: {arch}")
    else:
        print(f"Using specified model architecture: {arch}")
        
    # Load Class names
    try:
        class_names = load_class_names(args.class_labels)
    except Exception as e:
        print(f"Error loading class labels: {e}", file=sys.stderr)
        sys.exit(1)
        
    # Load Checkpoint
    try:
        model = load_model(args.checkpoint, device, len(class_names), arch=arch)
    except Exception as e:
        print(f"\n[Error] Failed to load model or checkpoint:", file=sys.stderr)
        print(f"{e}", file=sys.stderr)
        print("\nPlease check that the checkpoint path is correct and matches the model architecture.", file=sys.stderr)
        sys.exit(1)
        
    # Load Image
    try:
        image = load_image(args.image)
    except Exception as e:
        print(f"\n[Error] Failed to load image:", file=sys.stderr)
        print(f"{e}", file=sys.stderr)
        sys.exit(1)
        
    # Inference
    try:
        top1_class, top1_conf, top3_preds = predict_image(model, image, class_names, device)
    except Exception as e:
        print(f"\n[Error] Inference failed:", file=sys.stderr)
        print(f"{e}", file=sys.stderr)
        sys.exit(1)
        
    # Print Results
    print("\n" + "=" * 40)
    print("           INFERENCE RESULTS")
    print("=" * 40)
    print(f"Top-1 Prediction: {top1_class}")
    print(f"Confidence:       {top1_conf * 100:.2f}%")
    print("-" * 40)
    print("Top-3 Alternatives:")
    for i, (name, conf) in enumerate(top3_preds):
        print(f"  {i+1}. {name:<30} {conf * 100:.2f}%")
    print("=" * 40)
    
    # Warnings for low confidence
    if top1_conf < 0.80:
        print(f"\n[Warning] The model is unsure about this prediction (confidence is under 80%).")
        if any(name.startswith("Paddy_") for name, _ in top3_preds):
            print("Note: This dataset has known confusion among the paddy classes.")


if __name__ == "__main__":
    main()
