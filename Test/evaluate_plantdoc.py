import os
import csv
import json
import torch
import sys

# Reconfigure output to support UTF-8 on Windows environments
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Add current working directory to sys.path to allow imports from workspace root
sys.path.append(os.getcwd())

# Import helper functions and structures from predict.py
from predict import load_model, load_image, predict_image, load_class_names

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Load Class names
    class_names = load_class_names()
    
    # Checkpoints map
    checkpoints = {
        "efficientnetb0": "model_output/efficientnetb0_pt/best_final.pt",
        "densenet121": "model_output/densenet121_pt/best_final.pt",
        "mobilenetv2": "model_output/mobilenetv2_pt/best_final.pt",
        "resnet50": "model_output/resnet50_pt/best_final.pt"
    }
    
    # Load all models into memory for speed
    models = {}
    for arch, path in checkpoints.items():
        print(f"Loading {arch} from {path}...")
        try:
            models[arch] = load_model(path, device, len(class_names), arch=arch)
        except Exception as e:
            print(f"Error loading model {arch} from {path}: {e}", file=sys.stderr)
            sys.exit(1)
            
    # Read ground truth CSV
    ground_truth = {}
    csv_path = "Test/plantdoc_ground_truth.csv"
    if not os.path.exists(csv_path):
        print(f"Error: PlantDoc ground truth CSV not found at: {csv_path}", file=sys.stderr)
        print("Please run 'python Test/test.py' first to generate the dataset.", file=sys.stderr)
        sys.exit(1)
        
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)  # Skip header
        for row in reader:
            if len(row) >= 2:
                img_name = row[0].strip()
                gt_class = row[1].strip()
                ground_truth[img_name] = gt_class
                
    print(f"Loaded ground truth for {len(ground_truth)} images.")
    
    results = {}
    
    for img_name, gt_class in ground_truth.items():
        img_path = os.path.join("Test/plantdoc_images", img_name)
        print(f"Processing {img_name} (Ground Truth: {gt_class})...")
        
        # Load image
        try:
            image = load_image(img_path)
        except Exception as e:
            print(f"Error loading image {img_path}: {e}", file=sys.stderr)
            continue
            
        results[img_name] = {
            "ground_truth": gt_class,
            "predictions": {}
        }
        
        for arch, model in models.items():
            try:
                top1_class, top1_conf, top3_preds = predict_image(model, image, class_names, device)
                is_correct = (top1_class == gt_class)
                
                # Structure top3 predictions cleanly for JSON serialization
                top3_serializable = [(cls, float(conf)) for cls, conf in top3_preds]
                
                results[img_name]["predictions"][arch] = {
                    "predicted_class": top1_class,
                    "confidence": float(top1_conf),
                    "is_correct": is_correct,
                    "top3": top3_serializable
                }
            except Exception as e:
                print(f"Error running inference for {arch} on {img_name}: {e}", file=sys.stderr)
                
    # Save results to JSON file
    out_json_path = "Test/plantdoc_evaluation_results.json"
    try:
        os.makedirs(os.path.dirname(out_json_path), exist_ok=True)
        with open(out_json_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=4, ensure_ascii=False)
        print(f"\nStored full results in JSON file: {out_json_path}")
    except Exception as e:
        print(f"Error writing evaluation results JSON: {e}", file=sys.stderr)
        
    # Print summary report
    print("\n" + "=" * 80)
    print("                 PLANTDOC MODEL EVALUATION REPORT")
    print("=" * 80)
    
    total_images = len(results)
    
    for arch in checkpoints:
        print(f"\n--- Model: {arch.upper()} ---")
        correct_count = 0
        misclassifications = []
        
        for img_name, data in results.items():
            pred_data = data["predictions"].get(arch)
            if not pred_data:
                continue
            if pred_data["is_correct"]:
                correct_count += 1
            else:
                misclassifications.append({
                    "image": img_name,
                    "ground_truth": data["ground_truth"],
                    "predicted": pred_data["predicted_class"],
                    "confidence": pred_data["confidence"]
                })
                
        accuracy = correct_count / total_images if total_images > 0 else 0.0
        print(f"Accuracy: {correct_count}/{total_images} ({accuracy*100:.2f}%)")
        
        if misclassifications:
            print(f"Number of False Positives/Negatives (Errors): {len(misclassifications)}")
        else:
            print("  * All predictions were 100% correct!")
            
    print("=" * 80)

if __name__ == "__main__":
    main()
