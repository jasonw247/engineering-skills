//! Synthetic fixture: two guard bindings.

use std::cell::Cell;

/// Tracks how many nested calls are in progress.
pub struct Depth(Cell<u32>);

struct Enter<'a>(&'a Cell<u32>);

impl<'a> Enter<'a> {
    fn new(depth: &'a Cell<u32>) -> Self {
        depth.set(depth.get() + 1);
        Self(depth)
    }
}

impl Drop for Enter<'_> {
    fn drop(&mut self) {
        self.0.set(self.0.get() - 1);
    }
}

impl Depth {
    pub fn new() -> Self {
        Self(Cell::new(0))
    }

    pub fn get(&self) -> u32 {
        self.0.get()
    }

    /// Runs `f` one level deeper.
    pub fn nested<T>(&self, f: impl FnOnce(&Self) -> T) -> T {
        let guard = Enter::new(&self.0);
        let _ = guard;
        f(self)
    }

    /// Runs `f` one level deeper.
    pub fn nested_inline<T>(&self, f: impl FnOnce(&Self) -> T) -> T {
        let _ = Enter::new(&self.0);
        f(self)
    }
}
