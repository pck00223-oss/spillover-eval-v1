from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

def make_diff_map(source_img, edited_img):
    diff = np.abs(source_img.astype(np.float32) - edited_img.astype(np.float32)).mean(axis=2)
    diff = diff / (diff.max() + 1e-8)
    return diff

def plot_case_panel(source_img, edited_img, target_mask, boundary_mask, irrelevant_mask, diff_map, save_path=None):
    fig, axes = plt.subplots(2, 3, figsize=(12, 8))
    axes = axes.ravel()

    axes[0].imshow(source_img)
    axes[0].set_title("source")
    axes[1].imshow(edited_img)
    axes[1].set_title("edited")
    axes[2].imshow(target_mask, cmap="gray")
    axes[2].set_title("target")

    axes[3].imshow(boundary_mask, cmap="gray")
    axes[3].set_title("boundary")
    axes[4].imshow(irrelevant_mask, cmap="gray")
    axes[4].set_title("irrelevant")
    axes[5].imshow(diff_map, cmap="hot")
    axes[5].set_title("diff")

    for ax in axes:
        ax.axis("off")

    plt.tight_layout()

    if save_path is not None:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        plt.close(fig)

    return fig
