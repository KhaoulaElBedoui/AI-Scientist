"""
Quantum-Inspired Information Fusion Framework

This module implements quantum-inspired approaches to information fusion,
drawing from principles like superposition, entanglement, and interference.
"""

import argparse
import json
import numpy as np
import os
from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple


# ============================================================================
# Quantum-Inspired Fusion Modules
# ============================================================================

class QuantumSuperpositionFusion(nn.Module):
    """
    Fuses information using quantum superposition principle.
    Multiple information sources exist in superposition until measurement (fusion).
    """
    def __init__(self, input_dim: int, num_sources: int, hidden_dim: int = 64):
        super().__init__()
        self.num_sources = num_sources
        self.input_dim = input_dim
        
        # Amplitude and phase encoders for each source
        self.amplitude_encoders = nn.ModuleList([
            nn.Linear(input_dim, hidden_dim) for _ in range(num_sources)
        ])
        self.phase_encoders = nn.ModuleList([
            nn.Linear(input_dim, hidden_dim) for _ in range(num_sources)
        ])
        
        # Fusion layer
        self.fusion = nn.Linear(hidden_dim, hidden_dim)
        self.output = nn.Linear(hidden_dim, input_dim)
        
    def forward(self, sources: List[torch.Tensor]) -> torch.Tensor:
        """
        Args:
            sources: List of tensors, each of shape (batch, input_dim)
        Returns:
            Fused representation of shape (batch, input_dim)
        """
        # Encode each source as amplitude and phase
        amplitudes = []
        phases = []
        for i, source in enumerate(sources):
            amp = torch.sigmoid(self.amplitude_encoders[i](source))
            phase = torch.tanh(self.phase_encoders[i](source)) * np.pi
            amplitudes.append(amp)
            phases.append(phase)
        
        # Superposition: combine using complex representation
        real_parts = []
        imag_parts = []
        for amp, phase in zip(amplitudes, phases):
            real_parts.append(amp * torch.cos(phase))
            imag_parts.append(amp * torch.sin(phase))
        
        # Sum all sources (superposition)
        real_sum = torch.stack(real_parts).sum(dim=0)
        imag_sum = torch.stack(imag_parts).sum(dim=0)
        
        # Measurement: collapse to real values
        magnitude = torch.sqrt(real_sum**2 + imag_sum**2)
        fused = self.fusion(magnitude)
        output = self.output(F.relu(fused))
        
        return output


class QuantumEntanglementFusion(nn.Module):
    """
    Fuses information using quantum entanglement principle.
    Sources are correlated in a way that measuring one affects the other.
    """
    def __init__(self, input_dim: int, num_sources: int, hidden_dim: int = 64):
        super().__init__()
        self.num_sources = num_sources
        self.input_dim = input_dim
        
        # Entanglement matrix - creates correlations between sources
        self.entanglement_matrix = nn.Parameter(
            torch.randn(num_sources, num_sources) / np.sqrt(num_sources)
        )
        
        # Source encoders
        self.encoders = nn.ModuleList([
            nn.Linear(input_dim, hidden_dim) for _ in range(num_sources)
        ])
        
        # Fusion layers
        self.fusion = nn.Linear(hidden_dim * num_sources, hidden_dim)
        self.output = nn.Linear(hidden_dim, input_dim)
        
    def forward(self, sources: List[torch.Tensor]) -> torch.Tensor:
        """
        Args:
            sources: List of tensors, each of shape (batch, input_dim)
        Returns:
            Fused representation of shape (batch, input_dim)
        """
        # Encode each source
        encoded = [encoder(source) for encoder, source in zip(self.encoders, sources)]
        encoded_stack = torch.stack(encoded, dim=1)  # (batch, num_sources, hidden_dim)
        
        # Apply entanglement - correlate sources
        # Normalize entanglement matrix to be unitary-like
        ent_matrix = F.softmax(self.entanglement_matrix, dim=-1)
        
        # Apply entanglement transformation
        batch_size = encoded_stack.shape[0]
        entangled = torch.einsum('ij,bje->bie', ent_matrix, encoded_stack)
        
        # Flatten and fuse
        entangled_flat = entangled.reshape(batch_size, -1)
        fused = self.fusion(entangled_flat)
        output = self.output(F.relu(fused))
        
        return output


class QuantumInterferenceFusion(nn.Module):
    """
    Fuses information using quantum interference principle.
    Sources can constructively or destructively interfere.
    """
    def __init__(self, input_dim: int, num_sources: int, hidden_dim: int = 64):
        super().__init__()
        self.num_sources = num_sources
        self.input_dim = input_dim
        
        # Wave encoders for each source
        self.wave_encoders = nn.ModuleList([
            nn.Linear(input_dim, hidden_dim) for _ in range(num_sources)
        ])
        
        # Phase shift parameters for interference
        self.phase_shifts = nn.Parameter(torch.zeros(num_sources))
        
        # Fusion layers
        self.fusion = nn.Linear(hidden_dim, hidden_dim)
        self.output = nn.Linear(hidden_dim, input_dim)
        
    def forward(self, sources: List[torch.Tensor]) -> torch.Tensor:
        """
        Args:
            sources: List of tensors, each of shape (batch, input_dim)
        Returns:
            Fused representation of shape (batch, input_dim)
        """
        # Encode sources as waves
        waves = [encoder(source) for encoder, source in zip(self.wave_encoders, sources)]
        
        # Apply phase shifts and create interference pattern
        interference = torch.zeros_like(waves[0])
        for i, wave in enumerate(waves):
            phase = self.phase_shifts[i]
            # Create interference using cosine modulation
            interference += wave * torch.cos(phase)
        
        # Normalize by number of sources
        interference = interference / self.num_sources
        
        # Fuse and output
        fused = self.fusion(F.relu(interference))
        output = self.output(F.relu(fused))
        
        return output


class BaselineFusion(nn.Module):
    """
    Baseline fusion using simple concatenation and MLP.
    """
    def __init__(self, input_dim: int, num_sources: int, hidden_dim: int = 64):
        super().__init__()
        self.num_sources = num_sources
        self.input_dim = input_dim
        
        self.fusion = nn.Sequential(
            nn.Linear(input_dim * num_sources, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, input_dim)
        )
        
    def forward(self, sources: List[torch.Tensor]) -> torch.Tensor:
        """
        Args:
            sources: List of tensors, each of shape (batch, input_dim)
        Returns:
            Fused representation of shape (batch, input_dim)
        """
        concatenated = torch.cat(sources, dim=-1)
        return self.fusion(concatenated)


# ============================================================================
# Dataset and Task
# ============================================================================

class MultiSourceDataset(Dataset):
    """
    Synthetic dataset with multiple noisy sources and a clean target.
    Simulates sensor fusion or multi-modal learning scenario.
    """
    def __init__(self, num_samples: int = 1000, input_dim: int = 32, 
                 num_sources: int = 3, noise_level: float = 0.3):
        self.num_samples = num_samples
        self.input_dim = input_dim
        self.num_sources = num_sources
        self.noise_level = noise_level
        
        # Generate clean targets
        self.targets = torch.randn(num_samples, input_dim)
        
        # Generate noisy sources
        self.sources = []
        for _ in range(num_sources):
            # Each source is target + noise + bias
            noise = torch.randn(num_samples, input_dim) * noise_level
            bias = torch.randn(1, input_dim) * 0.5
            source = self.targets + noise + bias
            self.sources.append(source)
    
    def __len__(self):
        return self.num_samples
    
    def __getitem__(self, idx):
        sources = [source[idx] for source in self.sources]
        target = self.targets[idx]
        return sources, target


# ============================================================================
# Training and Evaluation
# ============================================================================

def train_epoch(model: nn.Module, dataloader: DataLoader, 
                optimizer: torch.optim.Optimizer, device: str) -> float:
    """Train for one epoch."""
    model.train()
    total_loss = 0.0
    
    for sources, targets in dataloader:
        sources = [s.to(device) for s in sources]
        targets = targets.to(device)
        
        optimizer.zero_grad()
        outputs = model(sources)
        loss = F.mse_loss(outputs, targets)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
    
    return total_loss / len(dataloader)


def evaluate(model: nn.Module, dataloader: DataLoader, device: str) -> Dict[str, float]:
    """Evaluate model performance."""
    model.eval()
    total_loss = 0.0
    total_mae = 0.0
    
    with torch.no_grad():
        for sources, targets in dataloader:
            sources = [s.to(device) for s in sources]
            targets = targets.to(device)
            
            outputs = model(sources)
            loss = F.mse_loss(outputs, targets)
            mae = F.l1_loss(outputs, targets)
            
            total_loss += loss.item()
            total_mae += mae.item()
    
    return {
        'mse': total_loss / len(dataloader),
        'mae': total_mae / len(dataloader)
    }


def run_experiment(fusion_type: str, input_dim: int = 32, num_sources: int = 3,
                   hidden_dim: int = 64, num_epochs: int = 100, 
                   batch_size: int = 32, lr: float = 0.001,
                   noise_level: float = 0.3, out_dir: str = "run_0") -> Dict:
    """
    Run a single experiment with specified fusion method.
    
    Args:
        fusion_type: One of ['baseline', 'superposition', 'entanglement', 'interference']
        input_dim: Dimension of input features
        num_sources: Number of information sources to fuse
        hidden_dim: Hidden dimension for fusion networks
        num_epochs: Number of training epochs
        batch_size: Batch size for training
        lr: Learning rate
        noise_level: Noise level in sources
        out_dir: Output directory for results
    
    Returns:
        Dictionary containing training history and final metrics
    """
    # Set device
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Using device: {device}")
    
    # Create datasets
    train_dataset = MultiSourceDataset(
        num_samples=1000, input_dim=input_dim, 
        num_sources=num_sources, noise_level=noise_level
    )
    val_dataset = MultiSourceDataset(
        num_samples=200, input_dim=input_dim,
        num_sources=num_sources, noise_level=noise_level
    )
    test_dataset = MultiSourceDataset(
        num_samples=200, input_dim=input_dim,
        num_sources=num_sources, noise_level=noise_level
    )
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
    
    # Create model
    if fusion_type == 'baseline':
        model = BaselineFusion(input_dim, num_sources, hidden_dim)
    elif fusion_type == 'superposition':
        model = QuantumSuperpositionFusion(input_dim, num_sources, hidden_dim)
    elif fusion_type == 'entanglement':
        model = QuantumEntanglementFusion(input_dim, num_sources, hidden_dim)
    elif fusion_type == 'interference':
        model = QuantumInterferenceFusion(input_dim, num_sources, hidden_dim)
    else:
        raise ValueError(f"Unknown fusion type: {fusion_type}")
    
    model = model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    
    # Training loop
    history = {
        'train_loss': [],
        'val_mse': [],
        'val_mae': []
    }
    
    print(f"\nTraining {fusion_type} fusion model...")
    for epoch in range(num_epochs):
        train_loss = train_epoch(model, train_loader, optimizer, device)
        val_metrics = evaluate(model, val_loader, device)
        
        history['train_loss'].append(train_loss)
        history['val_mse'].append(val_metrics['mse'])
        history['val_mae'].append(val_metrics['mae'])
        
        if (epoch + 1) % 20 == 0:
            print(f"Epoch {epoch+1}/{num_epochs} - "
                  f"Train Loss: {train_loss:.4f}, "
                  f"Val MSE: {val_metrics['mse']:.4f}, "
                  f"Val MAE: {val_metrics['mae']:.4f}")
    
    # Final evaluation on test set
    test_metrics = evaluate(model, test_loader, device)
    print(f"\nTest Results - MSE: {test_metrics['mse']:.4f}, MAE: {test_metrics['mae']:.4f}")
    
    # Save results
    os.makedirs(out_dir, exist_ok=True)
    
    results = {
        'fusion_type': fusion_type,
        'config': {
            'input_dim': input_dim,
            'num_sources': num_sources,
            'hidden_dim': hidden_dim,
            'num_epochs': num_epochs,
            'batch_size': batch_size,
            'lr': lr,
            'noise_level': noise_level
        },
        'history': history,
        'test_metrics': test_metrics
    }
    
    with open(os.path.join(out_dir, 'results.json'), 'w') as f:
        json.dump(results, f, indent=2)
    
    # Save model
    torch.save(model.state_dict(), os.path.join(out_dir, 'model.pt'))
    
    return results


def main():
    parser = argparse.ArgumentParser(description='Quantum-Inspired Information Fusion')
    parser.add_argument('--fusion_type', type=str, default='baseline',
                        choices=['baseline', 'superposition', 'entanglement', 'interference'],
                        help='Type of fusion method to use')
    parser.add_argument('--input_dim', type=int, default=32,
                        help='Dimension of input features')
    parser.add_argument('--num_sources', type=int, default=3,
                        help='Number of information sources')
    parser.add_argument('--hidden_dim', type=int, default=64,
                        help='Hidden dimension for fusion networks')
    parser.add_argument('--num_epochs', type=int, default=100,
                        help='Number of training epochs')
    parser.add_argument('--batch_size', type=int, default=32,
                        help='Batch size for training')
    parser.add_argument('--lr', type=float, default=0.001,
                        help='Learning rate')
    parser.add_argument('--noise_level', type=float, default=0.3,
                        help='Noise level in sources')
    parser.add_argument('--out_dir', type=str, default='run_0',
                        help='Output directory for results')
    
    args = parser.parse_args()
    
    results = run_experiment(
        fusion_type=args.fusion_type,
        input_dim=args.input_dim,
        num_sources=args.num_sources,
        hidden_dim=args.hidden_dim,
        num_epochs=args.num_epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        noise_level=args.noise_level,
        out_dir=args.out_dir
    )
    
    print("\nExperiment completed successfully!")
    print(f"Results saved to {args.out_dir}/")


if __name__ == '__main__':
    main()
