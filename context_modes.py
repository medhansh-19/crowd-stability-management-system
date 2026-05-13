"""
CSMS Context Modes
Different CSI thresholds and behaviors for different contexts
"""

# Context mode definitions
CONTEXT_MODES = {
    'general': {
        'name': 'General / Default',
        'description': 'Standard crowd monitoring',
        'icon': '🏢',
        'csi_stable': 30,
        'csi_unstable': 60,
        'expected_density': 0.15,
        'expected_movement': 50,
        'characteristics': 'Balanced thresholds for typical crowds'
    },
    
    'concert': {
        'name': 'Concert / Festival',
        'description': 'High-energy music events',
        'icon': '🎵',
        'csi_stable': 45,  # Higher tolerance
        'csi_unstable': 75,  # Dancing/jumping is normal
        'expected_density': 0.35,  # Dense crowds expected
        'expected_movement': 70,  # High movement is normal
        'characteristics': 'High density and movement are expected. Focus on sudden changes.'
    },
    
    'stadium': {
        'name': 'Stadium / Sports',
        'description': 'Sports events, stadiums',
        'icon': '⚽',
        'csi_stable': 35,
        'csi_unstable': 65,
        'expected_density': 0.25,
        'expected_movement': 40,
        'characteristics': 'Periodic surges (goals, breaks). Monitor entry/exit closely.'
    },
    
    'transit': {
        'name': 'Transit Hub',
        'description': 'Train stations, airports',
        'icon': '🚇',
        'csi_stable': 25,  # Lower tolerance
        'csi_unstable': 55,  # People in hurry
        'expected_density': 0.20,
        'expected_movement': 60,  # Directional flow important
        'characteristics': 'Directional flow critical. Bottlenecks very dangerous.'
    },
    
    'protest': {
        'name': 'Protest / Rally',
        'description': 'Public gatherings, protests',
        'icon': '📢',
        'csi_stable': 20,  # Very sensitive
        'csi_unstable': 50,
        'expected_density': 0.30,
        'expected_movement': 20,  # Often static
        'characteristics': 'Sudden movements = high risk. Monitor panic probability closely.'
    },
    
    'emergency': {
        'name': 'Emergency Evacuation',
        'description': 'Emergency situations',
        'icon': '🚨',
        'csi_stable': 15,  # Extremely sensitive
        'csi_unstable': 40,
        'expected_density': 0.15,
        'expected_movement': 80,  # Fast evacuation needed
        'characteristics': 'Exit flow critical. Any bottleneck = immediate alert.'
    },
    
    'shopping': {
        'name': 'Shopping Mall',
        'description': 'Retail spaces',
        'icon': '🛍️',
        'csi_stable': 30,
        'csi_unstable': 60,
        'expected_density': 0.18,
        'expected_movement': 35,
        'characteristics': 'Slow movement normal. Monitor chokepoints at entrances.'
    },
    
    'religious': {
        'name': 'Religious Gathering',
        'description': 'Temples, churches, mosques',
        'icon': '🕌',
        'csi_stable': 25,
        'csi_unstable': 55,
        'expected_density': 0.28,
        'expected_movement': 25,  # Often seated/standing
        'characteristics': 'Entry/exit surges common. Monitor ritual times closely.'
    }
}


def get_adjusted_risk_level(csi: float, context: str) -> str:
    """
    Get risk level adjusted for context
    
    Args:
        csi: Raw CSI score
        context: Context mode key
    
    Returns:
        Risk level string
    """
    mode = CONTEXT_MODES.get(context, CONTEXT_MODES['general'])
    
    if csi < mode['csi_stable']:
        return "Stable"
    elif csi < mode['csi_unstable']:
        return "Unstable"
    else:
        return "Critical"


def get_context_advice(metrics: dict, context: str) -> list:
    """
    Get context-specific advice
    
    Args:
        metrics: Current metrics
        context: Context mode
    
    Returns:
        List of recommendations
    """
    mode = CONTEXT_MODES.get(context, CONTEXT_MODES['general'])
    advice = []
    
    csi = metrics.get('csi', 0)
    density = metrics.get('density', 0)
    movement = metrics.get('movement_stability', 0)
    
    # Context-specific recommendations
    if context == 'concert':
        if density > mode['expected_density'] * 1.3:
            advice.append("🎵 Crowd density exceeding concert norms - consider crowd dispersal")
        if metrics.get('panic_probability', 0) > 40:
            advice.append("🎵 Elevated panic risk - increase security presence")
    
    elif context == 'transit':
        if metrics.get('bottleneck_score', 0) > 60:
            advice.append("🚇 Bottleneck detected - open additional gates/platforms")
        if metrics.get('directional_coherence', 0) < 40:
            advice.append("🚇 Chaotic movement - improve signage and crowd direction")
    
    elif context == 'emergency':
        if metrics.get('exit_rate', 0) < metrics.get('entry_rate', 0):
            advice.append("🚨 CRITICAL: Exit flow insufficient for evacuation")
        if movement < 60:
            advice.append("🚨 CRITICAL: Crowd movement too slow - clear obstacles")
    
    elif context == 'protest':
        if metrics.get('behavior_score', 0) > 50:
            advice.append("📢 Sudden behavior change - monitor for escalation")
        if density > 0.35:
            advice.append("📢 Dense crowd forming - risk of compression injury")
    
    elif context == 'stadium':
        net_flow = metrics.get('net_flow', 0)
        if abs(net_flow) > 10:
            advice.append("⚽ High entry/exit imbalance - manage gate flow")
    
    # General advice based on risk
    risk = get_adjusted_risk_level(csi, context)
    if risk == "Critical":
        advice.insert(0, f"🚨 CRITICAL for {mode['name']} context")
    elif risk == "Unstable":
        advice.insert(0, f"⚠️  Unstable conditions for {mode['name']}")
    
    if not advice:
        advice.append(f"✅ Normal conditions for {mode['name']}")
    
    return advice


def compare_to_expected(metrics: dict, context: str) -> dict:
    """
    Compare current metrics to expected values for context
    
    Args:
        metrics: Current metrics
        context: Context mode
    
    Returns:
        Comparison dictionary
    """
    mode = CONTEXT_MODES.get(context, CONTEXT_MODES['general'])
    
    density = metrics.get('density', 0)
    movement = metrics.get('movement_stability', 0)
    
    return {
        'density_vs_expected': density / mode['expected_density'] if mode['expected_density'] > 0 else 0,
        'movement_vs_expected': movement / mode['expected_movement'] if mode['expected_movement'] > 0 else 0,
        'density_status': 'Normal' if density <= mode['expected_density'] * 1.2 else 'High',
        'movement_status': 'Normal' if abs(movement - mode['expected_movement']) < 20 else 'Abnormal'
    }
