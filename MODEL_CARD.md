
# Model Card: Visual Quality Inspection

## 1. Model Details

**Model name:** Visual Quality Inspection Classifier

**Model version:** 1.0.0

**Architecture:** MobileNetV3 Small

**Framework:** PyTorch

**Input:** RGB image, resized to 224x224 pixels.

**Output:** DEFECT or NORMAL.

**Pretrained weights:** ImageNet.

The final classification layer was replaced with a layer containing two output classes.

## 2. Intended Use

The model is designed for educational demonstration of automated visual quality inspection of products on a conveyor.

The system receives an image of a product and returns a predicted class and confidence score.

If confidence is below 0.75, the result is marked for manual review.

The system also provides a fallback rule when model inference fails.

## 3. Factors & Data

**Input data:** Digital RGB images of products.

**Preprocessing:**
- Image resizing to 224x224 pixels.
- Conversion to tensor.
- Normalization using ImageNet mean and standard deviation.

**Training data:** The model uses pretrained ImageNet weights. The classification head was replaced with a two-class layer.

No fine-tuning on a real dataset of defective and normal products was performed.

## 4. Metrics & Evaluation

The model has not been evaluated on a labeled test dataset of defective and normal products.

Therefore, Precision, Recall, Accuracy and F1-score are not reported.

Component tests and API tests verify:
- Correct processing of valid requests.
- Handling of invalid images.
- Prediction response structure.
- Manual review threshold.
- Fallback behavior.

## 5. Caveats & Limitations

- The model was not fine-tuned on industrial defect images.
- Predictions cannot be considered reliable industrial defect detection.
- The classification confidence does not guarantee actual prediction accuracy.
- The fallback rule is a demonstration heuristic based on image contrast.
- Fallback predictions always require manual review.
- Real industrial deployment requires training and evaluation on representative labeled product images.
