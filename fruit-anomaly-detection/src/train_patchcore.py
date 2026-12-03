from pathlib import Path
import torch

from anomalib.data import Folder
from anomalib.engine import Engine
from anomalib.models import Patchcore


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

FRUIT = "apple"

DATASET_ROOT = ROOT / "data_masked" / FRUIT                 # was data_prepared
RESULTS_DIR = ROOT / "results" / "patchcore_masked" / FRUIT  # was patchcore

BATCH_SIZE = 8
NUM_WORKERS = 0
SEED = 42


# ============================================================
# DATASET VERIFICATION
# ============================================================

def check_dataset():

    required_dirs = [
        DATASET_ROOT / "train" / "good",
        DATASET_ROOT / "val" / "good",
        DATASET_ROOT / "val" / "defect",
        DATASET_ROOT / "test" / "good",
        DATASET_ROOT / "test" / "defect",
    ]

    for directory in required_dirs:
        if not directory.exists():
            raise FileNotFoundError(
                f"Missing directory: {directory}"
            )

    print("\nDataset verification")
    print("--------------------")

    for split in ["train", "val", "test"]:
        for category in ["good", "defect"]:

            folder = DATASET_ROOT / split / category

            count = (
                len(list(folder.glob("*.png")))
                if folder.exists()
                else 0
            )

            print(f"{split}/{category}: {count}")

    train_count = len(
        list((DATASET_ROOT / "train" / "good").glob("*.png"))
    )

    if train_count == 0:
        raise ValueError("No healthy training images found!")


# ============================================================
# CREATE ANOMALIB DATAMODULE
# ============================================================

def create_datamodule():

    datamodule = Folder(
        name=f"{FRUIT}_masked",

        root=str(DATASET_ROOT),

        # Training: healthy images only
        normal_dir="train/good",

        # Evaluation: defective images
        abnormal_dir=[
            "val/defect",
            "test/defect",
        ],

        # Evaluation: healthy images
        normal_test_dir=[
            "val/good",
            "test/good",
        ],

        # Use the provided evaluation folders
        test_split_mode="from_dir",

        # Split the evaluation pool into validation and test
        val_split_mode="from_test",
        val_split_ratio=0.5,

        normal_split_ratio=0,

        train_batch_size=BATCH_SIZE,
        eval_batch_size=BATCH_SIZE,

        num_workers=NUM_WORKERS,
        seed=SEED,
    )

    return datamodule


# ============================================================
# TRAIN PATCHCORE
# ============================================================

def train():

    print("\n" + "=" * 55)
    print("PATCHCORE - FRUIT ANOMALY DETECTION")
    print("=" * 55)

    print(f"\nPyTorch: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")

    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("WARNING: Using CPU")

    # Verify dataset
    check_dataset()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Create datamodule
    print("\nCreating Anomalib datamodule...")

    datamodule = create_datamodule()

    datamodule.setup()

    print("Datamodule created successfully!")

    print(
        f"Training batches: "
        f"{len(datamodule.train_dataloader())}"
    )

    # Initialize model
    print("\nInitializing PatchCore...")

    model = Patchcore(
        backbone="wide_resnet50_2",
        layers=["layer2", "layer3"],
        pre_trained=True,
        coreset_sampling_ratio=0.01,     # was 0.001
        num_neighbors=3,
    )

    # Initialize engine
    engine = Engine(
        default_root_dir=str(RESULTS_DIR),
        accelerator="auto",
        devices=1,
        max_epochs=1,
    )

    # Train and evaluate
    print("\nStarting PatchCore training...")
    print("Only healthy images are used for training.")

    results = engine.train(
        model=model,
        datamodule=datamodule,
    )

    print("\n" + "=" * 55)
    print("PATCHCORE EXPERIMENT COMPLETED")
    print("=" * 55)

    print("\nEvaluation results:")
    print(results)

    print(f"\nResults saved under:\n{RESULTS_DIR}")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    try:
        train()

    except torch.cuda.OutOfMemoryError:

        print("\nGPU OUT OF MEMORY!")
        print("Try reducing BATCH_SIZE from 8 to 4.")

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        raise

    except Exception as error:

        print("\nEXPERIMENT FAILED!")
        print(f"Error: {error}")

        raise
