"""
Pathway Real-Time Vector Index Server
Shim to re-export the aegis_pathway RealtimeIndex implementation.
"""

from aegis_pathway.realtime_index import RealtimeIndex, main

__all__ = ["RealtimeIndex"]

if __name__ == "__main__":
    main()
