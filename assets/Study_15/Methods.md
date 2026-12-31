# Comparing the 15 ingredient detectors

Use Comparison_15.xlsx for the tables, 02_Data/Figures.csv for captions and 03_Figures for the corresponding 300 dpi PNG and vector PDF files. The dashboard lists each plot alongside its source table. The public release excludes manuscript drafts, service credentials and trained weights.

## What the logs support

All 15 runs recorded 50 epochs at 640 pixels. The 362 training photographs supplied 2,896 training examples after augmentation. The validation and test splits contain 103 and 51 images. All validation epochs are one-based. Each model's peak uses the first epoch with the highest validation mAP50–95. Precision, recall, F1 and AP50 use that same epoch, even if a different epoch maximized those metrics. The saved best checkpoint can follow another selection rule. YOLOv7 uses its original training log. See 01_YOLO/Baseline_runs/Methods.txt for recovery details.

RT-DETR-L recorded the largest peak AP (0.647, epoch 17). YOLOv8n recorded the largest mean AP over epochs 41–50 (0.637). Five runs improved on the best score of their first 25 epochs. Those observations describe these runs. Establishing an early stopping policy requires independent confirmation.

AP averages ten overlap thresholds from 0.50 through 0.95 in steps of 0.05. The AP50 gap subtracts that average from AP50 at the same peak epoch. Precision and recall come from each trainer. For RetinaNet and Faster R-CNN the logged operating point uses IoU 0.50 and confidence 0.25. F1 in the validation tables equals 2PR/(P+R) from the two aggregate values. Do not equate it with mean per-class or support-weighted F1. Validation implementations, hardware and batch sizes differ. Compare loss trajectories within compatible trainers only. Missing values are left blank.

## How to read the eight additional figures

- Each window shows the mean of five consecutive epochs. Budget columns show the highest score available up to each indicated epoch. The interactive table accepts every limit from 1 to 50.
- The 0.600 threshold marks a descriptive milestone. Confirmation requires five consecutive values at or above it. A near-peak epoch is within 0.010 of the run maximum. Both cutoffs were chosen for exploration after training.
- The late mean and sample standard deviation use epochs 41–50. Within-run variation cannot estimate uncertainty across independent seeds.
- Gain after epoch 25 compares the 50-epoch maximum with the maximum through epoch 25. The AP50 gap measures sensitivity to stricter overlap criteria. Neither statistic establishes a causal explanation.
- Logged precision is retained in CSV. Figure labels and the workbook display scores to three decimal places. Rankings use unrounded data.

## Testing and reproducibility

Nine selected checkpoints share a test protocol on 51 photos with 610 boxes in 28 represented classes. See Methods.txt at the research root. Two YOLOv5 exports were separately rescored against the annotations. The remaining four runs have only validation evidence here. The 15-model curves are unsuitable for claiming a 15-way test winner.

Use python verify.py at the research root before any regeneration. Sources.csv lists the 120 file hashes used by the review. In a separate working directory containing a complete duplicate of the research release, run python Study_15/04_Methods/figures.py then python Study_15/04_Methods/budgets.py with Python 3.11, NumPy, pandas and Matplotlib. The first script imports build.py and refreshes the aligned tables and 66 review figures. The second checks the source hashes and builds the eight new figures, the learning and budget summaries and the combined index. These scripts write derived files. They do not retrain models, refresh the workbook or redeploy the website.
