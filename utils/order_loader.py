"""
Order Loader Utility
Loads and parses order files from the incoming folder.
"""

from pathlib import Path
import json
from typing import List
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class Order:
    """
    Represents a keychain order.
    """
    order_id: str
    source: str
    layout: str
    name: str
    note: str
    order_created_at: datetime
    image_path: Path
    json_path: Path
    status: str = "Pending"


def load_orders(incoming_folder: str | Path) -> List[Order]:
    """
    Load all orders from the incoming folder.
    
    Args:
        incoming_folder: Path to incoming orders folder (str or Path)
        
    Returns:
        List of Order objects sorted by order_created_at (oldest first)
    """
    orders = []
    incoming_path = Path(incoming_folder)
    
    if not incoming_path.exists():
        return orders
    
    # Find all JSON files
    json_files = list(incoming_path.glob('*.json'))
    
    for json_file in json_files:
        order_id = json_file.stem
        image_file = incoming_path / f"{order_id}.jpg"
        
        # Skip if image file doesn't exist (incomplete pair)
        if not image_file.exists():
            continue
        
        try:
            # Read JSON file
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            # Parse required fields
            order_id_from_json = data.get('order_id', order_id)
            source = data.get('source', 'unknown')
            layout = data.get('layout', 'fullcut')
            name = data.get('name', '')
            note = data.get('note', '')
            
            # Parse timestamp
            created_at_str = data.get('order_created_at', '')
            try:
                order_created_at = datetime.fromisoformat(created_at_str)
            except (ValueError, TypeError):
                # Fallback to file modification time if parsing fails
                order_created_at = datetime.fromtimestamp(json_file.stat().st_mtime)
            
            # Create Order object
            order = Order(
                order_id=order_id_from_json,
                source=source,
                layout=layout,
                name=name,
                note=note,
                order_created_at=order_created_at,
                image_path=image_file,
                json_path=json_file,
                status="Pending"
            )
            
            orders.append(order)
            
        except Exception as e:
            # Skip corrupted JSON files
            print(f"Error loading order {order_id}: {e}")
            continue
    
    # Sort by order_created_at (oldest first)
    orders.sort(key=lambda o: o.order_created_at)
    
    return orders

