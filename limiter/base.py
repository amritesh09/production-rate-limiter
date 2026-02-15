class RateLimiter:
    def allow(self, user_id: str) -> bool:
        raise NotImplementedError
