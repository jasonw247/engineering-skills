//! Synthetic fixture for the lint ratchet case.

/// Parses a `:port` suffix. Pre-existing code: panics on bad input.
pub fn port(text: &str) -> u16 {
    let digits = text
        .trim()
        .strip_prefix(':')
        .expect("invariant: callers pass a leading colon");
    digits.parse().unwrap()
}

/// Returns the first byte of a non-empty key.
pub fn first_byte(key: &[u8]) -> u8 {
    *key.first().expect("invariant: callers reject empty keys")
}
