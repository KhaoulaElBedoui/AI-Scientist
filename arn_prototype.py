"""
Amplitude Resonance Networks (ARN) - Prototype Implementation
Quantum-Inspired Information Fusion for The AI Scientist

Novel approach using complex amplitudes with semantic phases for
ensemble decision-making and idea generation.
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import json


@dataclass
class ComplexAmplitude:
    """Represents information as quantum-like complex amplitude"""
    magnitude: float  # Confidence/quality (0-1)
    phase: float      # Semantic orientation (0-2π)
    decay_rate: float = 0.01  # Temporal decay λ
    timestamp: float = 0.0
    metadata: Dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

    def to_complex(self, t: float = 0.0) -> complex:
        """Convert to complex number with time decay"""
        decay = np.exp(-self.decay_rate * (t - self.timestamp))
        return self.magnitude * decay * np.exp(1j * self.phase)

    def __add__(self, other: 'ComplexAmplitude') -> 'ComplexAmplitude':
        """Superposition of two amplitudes"""
        t = max(self.timestamp, other.timestamp)
        c1 = self.to_complex(t)
        c2 = other.to_complex(t)
        c_sum = c1 + c2
        return ComplexAmplitude(
            magnitude=abs(c_sum),
            phase=np.angle(c_sum),
            decay_rate=(self.decay_rate + other.decay_rate) / 2,
            timestamp=t
        )

    def coherence_with(self, other: 'ComplexAmplitude') -> float:
        """Compute phase coherence (-1 to 1)"""
        return np.cos(self.phase - other.phase)

    def __repr__(self):
        return f"ComplexAmplitude(|{self.magnitude:.3f}|∠{np.degrees(self.phase):.1f}°)"


class SemanticPhaseEncoder:
    """Converts text to quantum-like complex amplitude"""

    def __init__(self, embedding_dim: int = 384):
        self.embedding_dim = embedding_dim
        # Simplified: In real implementation, use sentence-transformers
        self.vocab = {}

    def encode(self, text: str, quality_score: float = 0.8) -> ComplexAmplitude:
        """
        Encode text as complex amplitude

        Args:
            text: Input text
            quality_score: Confidence/quality metric (0-1)

        Returns:
            ComplexAmplitude with semantic phase
        """
        # Simplified embedding (real version would use transformers)
        embedding = self._simple_embedding(text)

        # Project to 2D using PCA-like reduction
        x, y = self._reduce_to_2d(embedding)

        # Compute phase angle
        phase = np.arctan2(y, x)

        # Normalize phase to [0, 2π]
        phase = phase % (2 * np.pi)

        return ComplexAmplitude(
            magnitude=quality_score,
            phase=phase,
            timestamp=0.0,
            metadata={'text': text[:100]}  # Store snippet
        )

    def _simple_embedding(self, text: str) -> np.ndarray:
        """Simplified embedding for prototype"""
        # Hash-based embedding (replace with real embeddings)
        words = text.lower().split()
        embedding = np.zeros(self.embedding_dim)
        for word in words:
            idx = hash(word) % self.embedding_dim
            embedding[idx] += 1
        return embedding / (np.linalg.norm(embedding) + 1e-8)

    def _reduce_to_2d(self, embedding: np.ndarray) -> Tuple[float, float]:
        """Reduce to 2D for phase computation"""
        # Simplified: use first two principal components
        # Real version would use UMAP or PCA
        x = np.mean(embedding[:self.embedding_dim//2])
        y = np.mean(embedding[self.embedding_dim//2:])
        return x, y


class ResonanceFusionEngine:
    """Performs quantum-inspired information fusion with interference"""

    def __init__(self, coherence_threshold: float = 0.3):
        self.coherence_threshold = coherence_threshold

    def fuse(self, amplitudes: List[ComplexAmplitude],
             current_time: float = 0.0) -> ComplexAmplitude:
        """
        Fuse multiple amplitudes with quantum interference

        Args:
            amplitudes: List of ComplexAmplitude objects
            current_time: Current timestamp for decay calculation

        Returns:
            Fused ComplexAmplitude
        """
        if not amplitudes:
            return ComplexAmplitude(0.0, 0.0)

        # Compute coherence matrix
        coherence_matrix = self._compute_coherence_matrix(amplitudes)

        # Calculate resonance weights
        weights = self._resonance_weights(coherence_matrix)

        # Superpose with interference
        complex_sum = 0j
        for weight, amp in zip(weights, amplitudes):
            complex_sum += weight * amp.to_complex(current_time)

        # Create fused amplitude
        fused = ComplexAmplitude(
            magnitude=abs(complex_sum),
            phase=np.angle(complex_sum) % (2 * np.pi),
            decay_rate=np.mean([a.decay_rate for a in amplitudes]),
            timestamp=current_time,
            metadata={
                'num_fused': len(amplitudes),
                'avg_coherence': np.mean(coherence_matrix),
                'phase_variance': self._phase_variance(amplitudes)
            }
        )

        return fused

    def _compute_coherence_matrix(self,
                                   amplitudes: List[ComplexAmplitude]) -> np.ndarray:
        """Compute N×N phase coherence matrix"""
        n = len(amplitudes)
        matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i == j:
                    matrix[i, j] = 1.0
                else:
                    matrix[i, j] = amplitudes[i].coherence_with(amplitudes[j])
        return matrix

    def _resonance_weights(self, coherence_matrix: np.ndarray) -> np.ndarray:
        """
        Compute resonance weights based on coherence
        High coherence → amplified weight (constructive interference)
        Low coherence → reduced weight (destructive interference)
        """
        # Average coherence per item
        avg_coherence = np.mean(coherence_matrix, axis=1)

        # Apply resonance amplification
        weights = np.exp(avg_coherence)  # Exponential amplification

        # Normalize
        weights = weights / np.sum(weights)

        return weights

    def _phase_variance(self, amplitudes: List[ComplexAmplitude]) -> float:
        """Compute circular variance of phases"""
        phases = [a.phase for a in amplitudes]
        # Circular variance: 1 - |mean of unit vectors|
        mean_vector = np.mean([np.exp(1j * p) for p in phases])
        return 1.0 - abs(mean_vector)

    def detect_consensus(self, amplitudes: List[ComplexAmplitude]) -> Dict:
        """
        Detect consensus strength through interference pattern

        Returns:
            Dict with consensus metrics
        """
        coherence_matrix = self._compute_coherence_matrix(amplitudes)
        phase_var = self._phase_variance(amplitudes)

        fused = self.fuse(amplitudes)

        return {
            'consensus_strength': fused.magnitude,
            'phase_variance': phase_var,
            'avg_coherence': np.mean(coherence_matrix),
            'interpretation': self._interpret_consensus(
                fused.magnitude, phase_var
            )
        }

    def _interpret_consensus(self, magnitude: float, phase_var: float) -> str:
        """Interpret consensus pattern"""
        if magnitude > 0.7 and phase_var < 0.3:
            return "Strong consensus - high confidence"
        elif magnitude > 0.5 and phase_var < 0.5:
            return "Moderate consensus"
        elif phase_var > 0.7:
            return "High disagreement - conflicting evidence"
        else:
            return "Weak signal - insufficient evidence"


class EntanglementGraph:
    """Manages quantum-like correlations between information units"""

    def __init__(self):
        self.nodes: Dict[str, ComplexAmplitude] = {}
        self.edges: Dict[Tuple[str, str], float] = {}

    def add_node(self, node_id: str, amplitude: ComplexAmplitude):
        """Add information node"""
        self.nodes[node_id] = amplitude

    def entangle(self, id1: str, id2: str, strength: float = 0.5):
        """Create bidirectional entanglement link"""
        self.edges[(id1, id2)] = strength
        self.edges[(id2, id1)] = strength

    def get_neighbors(self, node_id: str) -> List[Tuple[str, float]]:
        """Get entangled neighbors"""
        neighbors = []
        for (n1, n2), strength in self.edges.items():
            if n1 == node_id:
                neighbors.append((n2, strength))
        return neighbors

    def propagate_update(self, node_id: str,
                        delta_amplitude: ComplexAmplitude,
                        alpha: float = 0.1):
        """
        Propagate update through entanglement links (non-local update)

        Args:
            node_id: Source node
            delta_amplitude: Change in amplitude
            alpha: Coupling strength
        """
        if node_id not in self.nodes:
            return

        source = self.nodes[node_id]
        neighbors = self.get_neighbors(node_id)

        for neighbor_id, link_strength in neighbors:
            if neighbor_id not in self.nodes:
                continue

            neighbor = self.nodes[neighbor_id]

            # Phase coupling: stronger effect when phases align
            phase_coupling = source.coherence_with(neighbor)

            # Compute update magnitude
            update_strength = alpha * link_strength * phase_coupling

            # Apply update
            delta_complex = delta_amplitude.to_complex() * update_strength
            new_magnitude = neighbor.magnitude + abs(delta_complex)
            new_phase = neighbor.phase + np.angle(delta_complex)

            self.nodes[neighbor_id] = ComplexAmplitude(
                magnitude=np.clip(new_magnitude, 0, 1),
                phase=new_phase % (2 * np.pi),
                decay_rate=neighbor.decay_rate,
                timestamp=neighbor.timestamp,
                metadata=neighbor.metadata
            )

    def find_resonant_cluster(self, query_amplitude: ComplexAmplitude,
                             threshold: float = 0.5) -> List[str]:
        """Find nodes with high phase coherence to query"""
        resonant = []
        for node_id, amplitude in self.nodes.items():
            coherence = query_amplitude.coherence_with(amplitude)
            if coherence > threshold:
                resonant.append(node_id)
        return resonant


class QuantumMeasurement:
    """Handles probabilistic decision-making with wave function collapse"""

    def measure(self, superposed_state: ComplexAmplitude,
                options: List[str],
                option_phases: Optional[List[float]] = None) -> Tuple[str, float]:
        """
        Perform quantum measurement on superposed state

        Args:
            superposed_state: Fused amplitude from multiple sources
            options: Possible outcomes
            option_phases: Phase angle for each option (if known)

        Returns:
            (chosen_option, confidence)
        """
        # Generate or use provided phases
        if option_phases is None:
            option_phases = [2 * np.pi * i / len(options)
                           for i in range(len(options))]

        # Compute probability distribution using Born rule
        probs = self._born_rule(superposed_state, option_phases)

        # Sample with quantum probabilities
        choice_idx = np.random.choice(len(options), p=probs)
        choice = options[choice_idx]
        confidence = probs[choice_idx]

        return choice, confidence

    def _born_rule(self, state: ComplexAmplitude,
                   option_phases: List[float]) -> np.ndarray:
        """
        Born rule: P(x) = |⟨x|ψ⟩|²
        Probability is squared magnitude of amplitude projection
        """
        state_complex = state.to_complex()

        # Project onto each option's basis state
        projections = []
        for phase in option_phases:
            basis = np.exp(1j * phase)
            # Inner product (simplified)
            projection = state_complex * np.conj(basis)
            projections.append(abs(projection))

        # Convert to probabilities
        probs = np.array([p**2 for p in projections])
        probs = probs / (np.sum(probs) + 1e-10)  # Normalize

        return probs


# ============================================================================
# DEMONSTRATION & TESTING
# ============================================================================

def demo_basic_interference():
    """Demonstrate constructive and destructive interference"""
    print("=" * 70)
    print("DEMO 1: Basic Quantum Interference")
    print("=" * 70)

    encoder = SemanticPhaseEncoder()
    fusion = ResonanceFusionEngine()

    # Create two aligned ideas (similar concepts)
    idea1 = encoder.encode(
        "Use attention mechanism to improve model performance",
        quality_score=0.8
    )
    idea2 = encoder.encode(
        "Apply attention layers for better accuracy",
        quality_score=0.7
    )

    print(f"\nIdea 1: {idea1}")
    print(f"Idea 2: {idea2}")
    print(f"Coherence: {idea1.coherence_with(idea2):.3f}")

    # Fuse with constructive interference
    fused = fusion.fuse([idea1, idea2])
    print(f"\nFused (Constructive): {fused}")
    print(f"Magnitude amplification: {fused.magnitude / ((idea1.magnitude + idea2.magnitude)/2):.2f}x")

    # Create opposing ideas
    idea3 = encoder.encode(
        "Deep neural networks with many layers",
        quality_score=0.8
    )
    idea4 = encoder.encode(
        "Shallow models with few parameters",
        quality_score=0.7
    )

    print(f"\n\nIdea 3: {idea3}")
    print(f"Idea 4: {idea4}")
    print(f"Coherence: {idea3.coherence_with(idea4):.3f}")

    fused_destructive = fusion.fuse([idea3, idea4])
    print(f"\nFused (Destructive): {fused_destructive}")
    print(f"Magnitude reduction: {fused_destructive.magnitude / ((idea3.magnitude + idea4.magnitude)/2):.2f}x")


def demo_ensemble_reviews():
    """Demonstrate review aggregation with phase coherence"""
    print("\n\n" + "=" * 70)
    print("DEMO 2: Ensemble Review Aggregation")
    print("=" * 70)

    encoder = SemanticPhaseEncoder()
    fusion = ResonanceFusionEngine()

    # Three reviewers with strong agreement
    reviews_consensus = [
        encoder.encode("This paper presents novel and significant contributions", 0.9),
        encoder.encode("Excellent work with important implications", 0.85),
        encoder.encode("Strong paper with valuable insights", 0.88),
    ]

    consensus_metrics = fusion.detect_consensus(reviews_consensus)
    print("\nScenario 1: Strong Consensus")
    print(f"Reviews: {reviews_consensus}")
    print(f"Consensus Strength: {consensus_metrics['consensus_strength']:.3f}")
    print(f"Phase Variance: {consensus_metrics['phase_variance']:.3f}")
    print(f"Interpretation: {consensus_metrics['interpretation']}")

    # Three reviewers with disagreement
    reviews_conflict = [
        encoder.encode("This paper is groundbreaking and innovative", 0.9),
        encoder.encode("Serious methodological flaws undermine conclusions", 0.8),
        encoder.encode("Incremental work with limited novelty", 0.7),
    ]

    conflict_metrics = fusion.detect_consensus(reviews_conflict)
    print("\n\nScenario 2: High Disagreement")
    print(f"Reviews: {reviews_conflict}")
    print(f"Consensus Strength: {conflict_metrics['consensus_strength']:.3f}")
    print(f"Phase Variance: {conflict_metrics['phase_variance']:.3f}")
    print(f"Interpretation: {conflict_metrics['interpretation']}")


def demo_entanglement_propagation():
    """Demonstrate non-local information propagation"""
    print("\n\n" + "=" * 70)
    print("DEMO 3: Entanglement and Non-Local Updates")
    print("=" * 70)

    encoder = SemanticPhaseEncoder()
    graph = EntanglementGraph()

    # Create related ideas
    parent_idea = encoder.encode("Neural architecture search", 0.7)
    child1 = encoder.encode("Automated hyperparameter optimization", 0.6)
    child2 = encoder.encode("Evolutionary neural network design", 0.65)
    child3 = encoder.encode("Gradient-based architecture optimization", 0.7)

    # Build entanglement graph
    graph.add_node("parent", parent_idea)
    graph.add_node("child1", child1)
    graph.add_node("child2", child2)
    graph.add_node("child3", child3)

    # Entangle related concepts
    graph.entangle("parent", "child1", strength=0.8)
    graph.entangle("parent", "child2", strength=0.7)
    graph.entangle("parent", "child3", strength=0.9)

    print(f"\nBefore update:")
    print(f"Parent: {graph.nodes['parent']}")
    print(f"Child1: {graph.nodes['child1']}")
    print(f"Child2: {graph.nodes['child2']}")
    print(f"Child3: {graph.nodes['child3']}")

    # Update parent (e.g., experimental success)
    delta = ComplexAmplitude(magnitude=0.2, phase=parent_idea.phase)
    graph.propagate_update("parent", delta, alpha=0.3)

    print(f"\nAfter parent update (non-local propagation):")
    print(f"Parent: {graph.nodes['parent']}")
    print(f"Child1: {graph.nodes['child1']} (change: +{graph.nodes['child1'].magnitude - 0.6:.3f})")
    print(f"Child2: {graph.nodes['child2']} (change: +{graph.nodes['child2'].magnitude - 0.65:.3f})")
    print(f"Child3: {graph.nodes['child3']} (change: +{graph.nodes['child3'].magnitude - 0.7:.3f})")


def demo_quantum_decision():
    """Demonstrate probabilistic decision-making"""
    print("\n\n" + "=" * 70)
    print("DEMO 4: Quantum Measurement and Decision-Making")
    print("=" * 70)

    encoder = SemanticPhaseEncoder()
    fusion = ResonanceFusionEngine()
    measurement = QuantumMeasurement()

    # Multiple evidence sources
    evidence = [
        encoder.encode("Results strongly support hypothesis A", 0.9),
        encoder.encode("Data indicates hypothesis A is correct", 0.85),
        encoder.encode("Findings align with hypothesis A predictions", 0.8),
    ]

    # Fuse evidence
    fused_evidence = fusion.fuse(evidence)
    print(f"\nFused Evidence: {fused_evidence}")

    # Make decision
    options = ["Hypothesis A", "Hypothesis B", "Hypothesis C", "Uncertain"]

    print("\nRunning 10 quantum measurements:")
    results = []
    for i in range(10):
        choice, confidence = measurement.measure(fused_evidence, options)
        results.append(choice)
        if i < 5:  # Show first 5
            print(f"  Measurement {i+1}: {choice} (confidence: {confidence:.3f})")

    # Count outcomes
    from collections import Counter
    counts = Counter(results)
    print(f"\nOutcome distribution (10 trials):")
    for option, count in counts.most_common():
        print(f"  {option}: {count}/10 ({100*count/10:.0f}%)")


def demo_novelty_detection():
    """Demonstrate novelty as phase orthogonality"""
    print("\n\n" + "=" * 70)
    print("DEMO 5: Novelty Detection via Phase Orthogonality")
    print("=" * 70)

    encoder = SemanticPhaseEncoder()
    fusion = ResonanceFusionEngine()

    # Existing literature
    existing = [
        encoder.encode("Standard transformer architecture for NLP", 0.9),
        encoder.encode("BERT-style pretraining with masked language modeling", 0.85),
        encoder.encode("Attention-based sequence to sequence models", 0.88),
    ]

    # Fuse existing knowledge
    existing_fused = fusion.fuse(existing)
    print(f"Existing knowledge base: {existing_fused}")

    # Candidate new ideas
    candidates = [
        ("Incremental improvement to transformer layers", 0.8),
        ("Novel quantum-inspired fusion for ensemble learning", 0.7),
        ("Another attention mechanism variant", 0.75),
    ]

    print("\nNovelty analysis:")
    for text, quality in candidates:
        candidate = encoder.encode(text, quality)
        coherence = existing_fused.coherence_with(candidate)

        # Novelty score: orthogonality to existing work
        novelty_score = 1.0 - abs(coherence)

        print(f"\n  Candidate: {text}")
        print(f"  Amplitude: {candidate}")
        print(f"  Coherence with existing: {coherence:.3f}")
        print(f"  Novelty score: {novelty_score:.3f}")
        print(f"  Assessment: {'NOVEL ✓' if novelty_score > 0.5 else 'INCREMENTAL'}")


if __name__ == "__main__":
    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 10 + "AMPLITUDE RESONANCE NETWORKS (ARN)" + " " * 24 + "║")
    print("║" + " " * 8 + "Quantum-Inspired Information Fusion Prototype" + " " * 15 + "║")
    print("╚" + "═" * 68 + "╝")

    # Run all demonstrations
    demo_basic_interference()
    demo_ensemble_reviews()
    demo_entanglement_propagation()
    demo_quantum_decision()
    demo_novelty_detection()

    print("\n" + "=" * 70)
    print("DEMONSTRATIONS COMPLETE")
    print("=" * 70)
    print("\nKey Takeaways:")
    print("1. Constructive interference amplifies consensus")
    print("2. Destructive interference signals disagreement")
    print("3. Phase variance quantifies uncertainty")
    print("4. Entanglement enables non-local updates")
    print("5. Novelty emerges as phase orthogonality")
    print("\nNext steps: Integrate with AI Scientist system")
    print("=" * 70 + "\n")
