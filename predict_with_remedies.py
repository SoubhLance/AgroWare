#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
================================================================================
AGROWARE V2 - CROP DISEASE INFERENCE SCRIPTS
================================================================================

This file, together with `predict.py`, provides command-line interfaces (CLI)
and modular APIs to run disease classification on crop leaf images.

1. predict.py:
   Classifies a crop leaf image and prints the top predicted class, 
   top-3 alternatives with confidence scores, and uncertainty warnings.
   
   Example usage:
     # Local image path:
     python predict.py --image path/to/leaf.jpg
     
     # Image URL:
     python predict.py --image https://example.com/leaf.jpg
     
     # Custom checkpoint path:
     python predict.py --image path/to/leaf.jpg --checkpoint model_output/efficientnetb0_pt/best_final.pt

2. predict_with_remedies.py:
   Extends `predict.py` to retrieve and format treatment remedies from
   the localized knowledge base (`disease_remedies_in.json`).
   
   Example usage:
     # English output (default):
     python predict_with_remedies.py --image path/to/leaf.jpg
     
     # Hindi output:
     python predict_with_remedies.py --image path/to/leaf.jpg --lang hi
     
     # Punjabi output:
     python predict_with_remedies.py --image path/to/leaf.jpg --lang pa
     
     # Custom remedies database path:
     python predict_with_remedies.py --image path/to/leaf.jpg --kb custom_remedies.json

================================================================================
"""

import os
import sys
import json
import warnings
import argparse
from typing import Any, Dict, List

import torch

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

# Import helper functions and structures from predict.py
from predict import (
    CLASS_NAMES,
    load_class_names,
    load_model,
    load_image,
    predict_image,
    detect_arch_from_path
)

# Mapping from training class names to remedy knowledge base keys (if they differ)
CLASS_TO_KB_MAP = {
    "Wheat_Stripe_Rust": "Wheat_Yellow_Rust",
}

# Stub database in case disease_remedies_in.json is not present
STUB_REMEDIES = {
    "Corn_Common_Rust": {
        "crop": {
            "en": "Corn (Maize)",
            "hi": "मक्का",
            "pa": "ਮੱਕੀ"
        },
        "disease": {
            "en": "Common Rust",
            "hi": "आम जंग",
            "pa": "ਆਮ ਜੰਗ"
        },
        "symptoms": {
            "en": [
                "Small, circular to elongated brown pustules on both leaf surfaces",
                "Leaves turn yellow and dry prematurely"
            ],
            "hi": [
                "पत्तियों पर छोटे, गोल से लम्बे भूरे धब्बे",
                "पत्तियां पीली होकर सूख जाती हैं"
            ],
            "pa": [
                "ਪੱਤੀਆਂ 'ਤੇ ਛੋਟੇ, ਗੋਲ ਤੋਂ ਲੰਬੇ ਭੂਰੇ ਧੱਬੇ",
                "ਪੱਤੀਆਂ ਪੀਲੀਆਂ ਹੋ ਕੇ ਸੁੱਕ ਜਾਂਦੀਆਂ ਹਨ"
            ]
        },
        "chemical_control": {
            "en": [
                "Spray Mancozeb @ 2.5g per liter of water",
                "Propiconazole 25 EC @ 1ml per liter water"
            ],
            "hi": [
                "मैन्कोजेब @ 2.5 ग्राम प्रति लीटर पानी का छिड़काव करें",
                "प्रोपिकोनाजोल 25 ईसी @ 1 मिली प्रति लीटर पानी का छिड़काव करें"
            ],
            "pa": [
                "ਮੈਨਕੋਜ਼ੇਬ @ 2.5 ਗ੍ਰਾਮ ਪ੍ਰਤੀ ਲੀਟਰ ਪਾਣੀ ਦਾ ਛਿੜਕਾਅ ਕਰੋ",
                "ਪ੍ਰੋਪੀਕੋਨਾਜ਼ੋਲ 25 ਈਸੀ @ 1 ਮਿ.ਲੀ. ਪ੍ਰਤੀ ਲੀਟਰ ਪਾਣੀ ਦਾ ਛਿੜਕਾਅ ਕਰੋ"
            ]
        },
        "organic_remedies": {
            "en": [
                "Neem oil (5ml/L water) + liquid soap (1ml/L) - Spray weekly",
                "Trichoderma viride seed treatment"
            ],
            "hi": [
                "नीम तेल (5ml/L पानी) + तरल साबुन (1ml/L) - साप्ताहिक छिड़काव",
                "ट्राइकोडर्मा विरिडे बीज उपचार"
            ],
            "pa": [
                "ਨਿੰਮ ਦਾ ਤੇਲ (5ml/L ਪਾਣੀ) + ਤਰਲ ਸਾਬਣ (1ml/L) - ਹਫਤਾਵਾਰੀ ਛਿੜਕਾਅ",
                "ਟ੍ਰਾਈਕੋਡਰਮਾ ਵਿਰਾਈਡ ਬੀਜ ਉਪਚਾਰ"
            ]
        },
        "prevention": {
            "en": [
                "Plant resistant hybrids",
                "Avoid continuous maize cropping - rotate with wheat or pulses"
            ],
            "hi": [
                "प्रतिरोधी संकर किस्में लगाएं",
                "लगातार मक्का न लगाएं - गेहूं या दालों के साथ फसल चक्र अपनाएं"
            ],
            "pa": [
                "ਰੋਧਕ ਹਾਈਬ੍ਰਿਡ ਕਿਸਮਾਂ ਲਗਾਓ",
                "ਲਗਾਤਾਰ ਮੱਕੀ ਨਾ ਲਗਾਓ - ਕਣਕ ਜਾਂ ਦਾਲਾਂ ਨਾਲ ਫ਼ਸਲ ਚੱਕਰ ਅਪਣਾਓ"
            ]
        },
        "emergency_contact": {
            "en": "Kisan Call Center: 1800-180-1551 (Toll Free)",
            "hi": "किसान कॉल सेंटर: 1800-180-1551 (टोल फ्री)",
            "pa": "ਕਿਸਾਨ ਕਾਲ ਸੈਂਟਰ: 1800-180-1551 (ਟੋਲ ਫਰੀ)"
        }
    },
    "Wheat_Yellow_Rust": {
        "crop": {
            "en": "Wheat",
            "hi": "गेहूं",
            "pa": "ਕਣਕ"
        },
        "disease": {
            "en": "Yellow Rust (Stripe Rust)",
            "hi": "पीला रतुआ",
            "pa": "ਪੀਲਾ ਰਤੂਆ"
        },
        "symptoms": {
            "en": [
                "Yellow stripe-like pustules on leaf surface",
                "Reddish-brown or yellow spores rub off easily on fingers"
            ],
            "hi": [
                "पत्ती की सतह पर पीले पट्टी जैसे धब्बे",
                "लाल-भूरे या पीले बीजाणु उंगलियों पर आसानी से लग जाते हैं"
            ],
            "pa": [
                "ਪੱਤੇ ਦੀ ਸਤ੍ਹਾ 'ਤੇ ਪੀਲੇ ਪੱਟੀ ਵਰਗੇ ਧੱਬੇ",
                "ਲਾਲ-ਭੂਰੇ ਜਾਂ ਪੀਲੇ ਬੀਜਾਣੂ ਉਂਗਲਾਂ 'ਤੇ ਆਸਾਨੀ ਨਾਲ ਲੱਗ ਜਾਂਦੇ ਹਨ"
            ]
        },
        "chemical_control": {
            "en": [
                "Propiconazole 25% EC @ 1 ml/litre of water",
                "Tebuconazole 250 EC @ 1 ml/litre of water"
            ],
            "hi": [
                "प्रोपिकोनाजोल 25% ईसी @ 1 मिली/लीटर पानी का छिड़काव करें",
                "टेबुकोनाजोल 250 ईसी @ 1 मिली/लीटर पानी का छिड़काव करें"
            ],
            "pa": [
                "ਪ੍ਰੋਪੀਕੋਨਾਜ਼ੋਲ 25% ਈਸੀ @ 1 ਮਿ.ਲੀ./ਲੀਟਰ ਪਾਣੀ ਦਾ ਛਿੜਕਾਅ ਕਰੋ",
                "ਟੇਬੁਕੋਨਾਜ਼ੋਲ 250 ਈਸੀ @ 1 ਮਿ.ਲੀ./ਲੀਟਰ ਪਾਣੀ ਦਾ ਛਿੜਕਾਅ ਕਰੋ"
            ]
        },
        "organic_remedies": {
            "en": [
                "Use resistant crop varieties",
                "Apply neem oil spray at first sign"
            ],
            "hi": [
                "प्रतिरोधी फसल किस्मों का उपयोग करें",
                "पहले लक्षण दिखने पर नीम के तेल का छिड़काव करें"
            ],
            "pa": [
                "ਰੋਧਕ ਫਸਲ ਕਿਸਮਾਂ ਦੀ ਵਰਤੋਂ ਕਰੋ",
                "ਪਹਿਲੇ ਲੱਛਣ 'ਤੇ ਨਿੰਮ ਦੇ ਤੇਲ ਦਾ ਛਿੜਕਾਅ ਕਰੋ"
            ]
        },
        "prevention": {
            "en": [
                "Sow early in the season",
                "Avoid excess nitrogen fertilizer"
            ],
            "hi": [
                "मौसम की शुरुआत में बुवाई करें",
                "अत्यधिक नाइट्रोजन उर्वरक से बचें"
            ],
            "pa": [
                "ਸੀਜ਼ਨ ਦੇ ਸ਼ੁਰੂ ਵਿੱਚ ਬਿਜਾਈ ਕਰੋ",
                "ਬਹੁਤ ਜ਼ਿਆਦਾ ਨਾਈਟ੍ਰੋਜਨ ਖਾਦ ਤੋਂ ਬਚੋ"
            ]
        },
        "emergency_contact": {
            "en": "Kisan Call Center: 1800-180-1551 (Toll Free)",
            "hi": "किसान कॉल सेंटर: 1800-180-1551 (टोल फ्री)",
            "pa": "ਕਿਸਾਨ ਕਾਲ ਸੈਂਟਰ: 1800-180-1551 (ਟੋਲ ਫਰੀ)"
        }
    }
}


def load_remedy_kb(kb_path: str) -> Dict[str, Any]:
    """
    Loads the remedy knowledge base from a JSON file.
    If the file does not exist, creates a stub JSON file with representative entries and warns the user.

    Args:
        kb_path: Path to the remedies JSON file.

    Returns:
        A dictionary containing the remedies database.
    """
    if os.path.exists(kb_path):
        try:
            with open(kb_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            warnings.warn(f"Warning: Failed to load remedies database '{kb_path}': {e}. Using internal stub database.", UserWarning)
            return STUB_REMEDIES
    else:
        # Create a stub file if it doesn't exist
        print(f"\n[Warning] Remedy knowledge base file not found at '{kb_path}'.")
        print("Creating a stub remedies file with example entries for demonstration...")
        try:
            os.makedirs(os.path.dirname(os.path.abspath(kb_path)), exist_ok=True)
            with open(kb_path, 'w', encoding='utf-8') as f:
                json.dump(STUB_REMEDIES, f, indent=4, ensure_ascii=False)
            print(f"Stub file successfully written to '{kb_path}'.")
            print("Please note: The full 25-class knowledge base still needs to be populated.")
        except Exception as e:
            print(f"Error writing stub file: {e}. Running with in-memory stub instead.", file=sys.stderr)
        return STUB_REMEDIES


def get_localized_value(field: Any, lang: str, fallback_lang: str = "en") -> str:
    """
    Retrieves the localized string value from a dictionary or string.
    Falls back to English if the requested language is missing or has an empty value.

    Args:
        field: The field to localize (string or dict).
        lang: Target language code (e.g. 'en', 'hi', 'pa').
        fallback_lang: Fallback language code.

    Returns:
        The localized string value.
    """
    if field is None:
        return ""
    if isinstance(field, str):
        return field
    if isinstance(field, dict):
        val = field.get(lang)
        if val and str(val).strip():
            return str(val)
        # Try fallback
        val = field.get(fallback_lang)
        if val and str(val).strip():
            return str(val)
        # Return first non-empty value in the dictionary
        for k, v in field.items():
            if v and str(v).strip():
                return str(v)
    return str(field)


def get_localized_list(field: Any, lang: str, fallback_lang: str = "en") -> List[str]:
    """
    Retrieves the localized list of strings from a dictionary or list.
    Falls back to English if the requested language is missing or has an empty value.

    Args:
        field: The field to localize (list or dict).
        lang: Target language code (e.g. 'en', 'hi', 'pa').
        fallback_lang: Fallback language code.

    Returns:
        A list of localized strings.
    """
    if field is None:
        return []
    if isinstance(field, list):
        return [str(item) for item in field]
    if isinstance(field, dict):
        lst = field.get(lang)
        if lst and isinstance(lst, list):
            return [str(item) for item in lst]
        # Try fallback
        lst = field.get(fallback_lang)
        if lst and isinstance(lst, list):
            return [str(item) for item in lst]
        # Return first non-empty list in the dictionary
        for k, v in field.items():
            if v and isinstance(v, list):
                return [str(item) for item in v]
    return [str(field)]


def display_remedy(remedy_data: Dict[str, Any], class_name: str, lang: str):
    """
    Formats and prints the disease remedy information cleanly.

    Args:
        remedy_data: Dictionary containing the specific disease remedy record.
        class_name: The raw predicted class name.
        lang: Selected language code.
    """
    crop = get_localized_value(remedy_data.get("crop"), lang)
    disease = get_localized_value(remedy_data.get("disease"), lang)
    
    # Severity can be in "severity_levels" (localized dict) or "severity" (flat string)
    severity_val = ""
    severity_levels = remedy_data.get("severity_levels")
    if severity_levels:
        if isinstance(severity_levels, dict):
            levels = []
            for lvl, desc in severity_levels.items():
                desc_str = get_localized_value(desc, lang)
                levels.append(f"{lvl.upper()}: {desc_str}")
            severity_val = "\n" + "\n".join(f"    * {item}" for item in levels)
        else:
            severity_val = get_localized_value(severity_levels, lang)
    else:
        severity_val = get_localized_value(remedy_data.get("severity"), lang)

    symptoms = get_localized_list(remedy_data.get("symptoms"), lang)
    chem_control = get_localized_list(remedy_data.get("chemical_control"), lang)
    org_remedies = get_localized_list(remedy_data.get("organic_remedies") if "organic_remedies" in remedy_data else remedy_data.get("organic_alternatives"), lang) if "organic_remedies" in remedy_data or "organic_alternatives" in remedy_data else get_localized_list(remedy_data.get("organic_remedies"), lang)
    prevention = get_localized_list(remedy_data.get("prevention"), lang)
    cultural = get_localized_list(remedy_data.get("cultural_practices"), lang)
    yield_impact = get_localized_value(remedy_data.get("yield_impact"), lang)
    helpline = get_localized_value(remedy_data.get("emergency_contact") or remedy_data.get("helpline"), lang)

    print("\n" + "=" * 65)
    print(f"               TREATMENT GUIDANCE (Language: {lang.upper()})")
    print("=" * 65)
    print(f"Crop:               {crop or 'N/A'}")
    print(f"Disease Name:       {disease or 'N/A'} (Class: {class_name})")
    
    if severity_val:
        print(f"Severity / Guide:   {severity_val}")
        
    if symptoms:
        print("\nSymptoms:")
        for s in symptoms:
            print(f"  - {s}")
            
    if chem_control:
        print("\nChemical Control Options:")
        for c in chem_control:
            print(f"  - {c}")
            
    if org_remedies:
        print("\nOrganic / Natural Alternatives:")
        for o in org_remedies:
            print(f"  - {o}")
            
    if prevention:
        print("\nPreventive Measures:")
        for p in prevention:
            print(f"  - {p}")

    if cultural:
        print("\nCultural Practices:")
        for cp in cultural:
            print(f"  - {cp}")

    if yield_impact:
        print(f"\nYield Impact:       {yield_impact}")
        
    if helpline:
        print(f"\nHelpline / Contact:  {helpline}")
    print("=" * 65)


def main():
    parser = argparse.ArgumentParser(
        description="Classify crop diseases from a leaf image and provide treatment guidance."
    )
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
        "--kb",
        default="disease_remedies_in.json",
        help="Path to the remedies knowledge base JSON file (defaults to disease_remedies_in.json)."
    )
    parser.add_argument(
        "--lang",
        default="en",
        help="Language to display the remedies in: 'en' (English), 'hi' (Hindi), 'pa' (Punjabi). Defaults to 'en'."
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
        
    # Load Remedies Knowledge Base
    kb = load_remedy_kb(args.kb)
        
    # Inference
    try:
        top1_class, top1_conf, top3_preds = predict_image(model, image, class_names, device)
    except Exception as e:
        print(f"\n[Error] Inference failed:", file=sys.stderr)
        print(f"{e}", file=sys.stderr)
        sys.exit(1)
        
    # Print Prediction Results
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
            
    # Lookup Remedy
    # 1. Translate class name if needed (e.g. Wheat_Stripe_Rust -> Wheat_Yellow_Rust)
    kb_key = CLASS_TO_KB_MAP.get(top1_class, top1_class)
    
    remedy_record = kb.get(kb_key)
    if remedy_record:
        display_remedy(remedy_record, top1_class, args.lang)
    else:
        print(f"\n[Warning] No remedy record found in the knowledge base '{args.kb}' for predicted class: '{top1_class}' (lookup key: '{kb_key}').")


if __name__ == "__main__":
    main()
