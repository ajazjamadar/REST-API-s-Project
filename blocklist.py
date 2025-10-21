"""
JWT Token Blocklist
Manages revoked/blocked JWT tokens for logout functionality
"""

# In-memory set to store revoked token JTIs (JWT IDs)
# In production, use Redis or a database for persistence
BLOCKLIST = set()


def add_token_to_blocklist(jti):
    """
    Add a token's JTI to the blocklist
    
    Args:
        jti (str): The JWT ID (jti claim) to block
    """
    BLOCKLIST.add(jti)


def is_token_revoked(jti):
    """
    Check if a token's JTI is in the blocklist
    
    Args:
        jti (str): The JWT ID to check
        
    Returns:
        bool: True if token is revoked, False otherwise
    """
    return jti in BLOCKLIST


def remove_token_from_blocklist(jti):
    """
    Remove a token from the blocklist (rarely used)
    
    Args:
        jti (str): The JWT ID to remove
    """
    BLOCKLIST.discard(jti)


def get_blocklist_size():
    """
    Get the current size of the blocklist
    
    Returns:
        int: Number of revoked tokens
    """
    return len(BLOCKLIST)


def clear_blocklist():
    """
    Clear all tokens from the blocklist (admin/maintenance only)
    WARNING: This will allow all previously revoked tokens to work again
    """
    BLOCKLIST.clear()


# Note: In production, consider using:
# 1. Redis - Fast, persistent, distributed
#    Example: redis_client.sadd("token_blocklist", jti)
#
# 2. Database - Persistent, queryable
#    Example: BlockedToken.create(jti=jti, created_at=datetime.now())
#
# 3. Token expiry cleanup - Remove expired tokens from blocklist
#    (tokens naturally expire, but keeping blocklist clean improves performance)
