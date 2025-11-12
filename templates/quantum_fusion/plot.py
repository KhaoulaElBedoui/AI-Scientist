"""
Plotting utilities for quantum-inspired information fusion experiments.
"""

import json
import os
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, List
import argparse


def plot_training_curves(run_dirs: List[str], save_path: str = None):
    """
    Plot training curves for multiple runs.
    
    Args:
        run_dirs: List of directories containing results.json files
        save_path: Path to save the plot (optional)
    """
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    for run_dir in run_dirs:
        results_path = os.path.join(run_dir, 'results.json')
        if not os.path.exists(results_path):
            print(f"Warning: {results_path} not found, skipping...")
            continue
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        fusion_type = results['fusion_type']
        history = results['history']
        
        # Plot training loss
        axes[0].plot(history['train_loss'], label=fusion_type, linewidth=2)
        
        # Plot validation MSE
        axes[1].plot(history['val_mse'], label=fusion_type, linewidth=2)
        
        # Plot validation MAE
        axes[2].plot(history['val_mae'], label=fusion_type, linewidth=2)
    
    # Configure subplots
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Training Loss (MSE)')
    axes[0].set_title('Training Loss')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Validation MSE')
    axes[1].set_title('Validation MSE')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    axes[2].set_xlabel('Epoch')
    axes[2].set_ylabel('Validation MAE')
    axes[2].set_title('Validation MAE')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Training curves saved to {save_path}")
    else:
        plt.savefig('training_curves.png', dpi=300, bbox_inches='tight')
        print("Training curves saved to training_curves.png")
    
    plt.close()


def plot_final_comparison(run_dirs: List[str], save_path: str = None):
    """
    Plot bar chart comparing final test performance across methods.
    
    Args:
        run_dirs: List of directories containing results.json files
        save_path: Path to save the plot (optional)
    """
    fusion_types = []
    test_mse = []
    test_mae = []
    
    for run_dir in run_dirs:
        results_path = os.path.join(run_dir, 'results.json')
        if not os.path.exists(results_path):
            print(f"Warning: {results_path} not found, skipping...")
            continue
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        fusion_types.append(results['fusion_type'])
        test_mse.append(results['test_metrics']['mse'])
        test_mae.append(results['test_metrics']['mae'])
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    x = np.arange(len(fusion_types))
    width = 0.6
    
    # Plot MSE
    bars1 = axes[0].bar(x, test_mse, width, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'][:len(fusion_types)])
    axes[0].set_xlabel('Fusion Method')
    axes[0].set_ylabel('Test MSE')
    axes[0].set_title('Test MSE Comparison')
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(fusion_types, rotation=45, ha='right')
    axes[0].grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar in bars1:
        height = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.4f}',
                    ha='center', va='bottom', fontsize=9)
    
    # Plot MAE
    bars2 = axes[1].bar(x, test_mae, width, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'][:len(fusion_types)])
    axes[1].set_xlabel('Fusion Method')
    axes[1].set_ylabel('Test MAE')
    axes[1].set_title('Test MAE Comparison')
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(fusion_types, rotation=45, ha='right')
    axes[1].grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar in bars2:
        height = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.4f}',
                    ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Final comparison saved to {save_path}")
    else:
        plt.savefig('final_comparison.png', dpi=300, bbox_inches='tight')
        print("Final comparison saved to final_comparison.png")
    
    plt.close()


def create_summary_table(run_dirs: List[str], save_path: str = None):
    """
    Create a summary table of all results.
    
    Args:
        run_dirs: List of directories containing results.json files
        save_path: Path to save the table (optional)
    """
    summary = []
    
    for run_dir in run_dirs:
        results_path = os.path.join(run_dir, 'results.json')
        if not os.path.exists(results_path):
            continue
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        fusion_type = results['fusion_type']
        test_mse = results['test_metrics']['mse']
        test_mae = results['test_metrics']['mae']
        final_train_loss = results['history']['train_loss'][-1]
        final_val_mse = results['history']['val_mse'][-1]
        
        summary.append({
            'Fusion Type': fusion_type,
            'Final Train Loss': f"{final_train_loss:.4f}",
            'Final Val MSE': f"{final_val_mse:.4f}",
            'Test MSE': f"{test_mse:.4f}",
            'Test MAE': f"{test_mae:.4f}"
        })
    
    # Print table
    print("\n" + "="*80)
    print("SUMMARY TABLE")
    print("="*80)
    print(f"{'Fusion Type':<20} {'Train Loss':<15} {'Val MSE':<15} {'Test MSE':<15} {'Test MAE':<15}")
    print("-"*80)
    for row in summary:
        print(f"{row['Fusion Type']:<20} {row['Final Train Loss']:<15} "
              f"{row['Final Val MSE']:<15} {row['Test MSE']:<15} {row['Test MAE']:<15}")
    print("="*80 + "\n")
    
    # Save to file
    if save_path:
        with open(save_path, 'w') as f:
            f.write("="*80 + "\n")
            f.write("SUMMARY TABLE\n")
            f.write("="*80 + "\n")
            f.write(f"{'Fusion Type':<20} {'Train Loss':<15} {'Val MSE':<15} {'Test MSE':<15} {'Test MAE':<15}\n")
            f.write("-"*80 + "\n")
            for row in summary:
                f.write(f"{row['Fusion Type']:<20} {row['Final Train Loss']:<15} "
                       f"{row['Final Val MSE']:<15} {row['Test MSE']:<15} {row['Test MAE']:<15}\n")
            f.write("="*80 + "\n")
        print(f"Summary table saved to {save_path}")


def generate_final_info(run_dirs: List[str], save_path: str = "final_info.json"):
    """
    Generate final_info.json file with statistics for all runs.
    This is used by the AI Scientist framework.
    
    Args:
        run_dirs: List of directories containing results.json files
        save_path: Path to save the final info
    """
    final_info = {}
    
    for run_dir in run_dirs:
        results_path = os.path.join(run_dir, 'results.json')
        if not os.path.exists(results_path):
            continue
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        fusion_type = results['fusion_type']
        
        # Calculate statistics
        train_losses = results['history']['train_loss']
        val_mses = results['history']['val_mse']
        val_maes = results['history']['val_mae']
        
        final_info[fusion_type] = {
            'means': {
                'final_train_loss': train_losses[-1],
                'final_val_mse': val_mses[-1],
                'final_val_mae': val_maes[-1],
                'test_mse': results['test_metrics']['mse'],
                'test_mae': results['test_metrics']['mae'],
                'min_val_mse': min(val_mses),
                'min_val_mae': min(val_maes)
            },
            'stds': {
                'train_loss_std': np.std(train_losses[-10:]),  # std of last 10 epochs
                'val_mse_std': np.std(val_mses[-10:]),
                'val_mae_std': np.std(val_maes[-10:])
            }
        }
    
    # Save to file
    with open(save_path, 'w') as f:
        json.dump(final_info, f, indent=2)
    
    print(f"Final info saved to {save_path}")
    return final_info


def main():
    parser = argparse.ArgumentParser(description='Plot quantum fusion results')
    parser.add_argument('--run_dirs', type=str, nargs='+', default=['run_0'],
                        help='Directories containing results')
    parser.add_argument('--out_dir', type=str, default='.',
                        help='Output directory for plots')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.out_dir, exist_ok=True)
    
    # Generate all plots and summaries
    print("Generating plots and summaries...")
    
    plot_training_curves(
        args.run_dirs,
        save_path=os.path.join(args.out_dir, 'training_curves.png')
    )
    
    plot_final_comparison(
        args.run_dirs,
        save_path=os.path.join(args.out_dir, 'final_comparison.png')
    )
    
    create_summary_table(
        args.run_dirs,
        save_path=os.path.join(args.out_dir, 'summary.txt')
    )
    
    generate_final_info(
        args.run_dirs,
        save_path=os.path.join(args.out_dir, 'final_info.json')
    )
    
    print("\nAll plots and summaries generated successfully!")


if __name__ == '__main__':
    main()
