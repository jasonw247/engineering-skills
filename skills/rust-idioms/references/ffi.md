# FFI idioms

Keep the `unsafe` surface small, make every pointer's lifetime and ownership explicit, and keep the Rust-side API idiomatic, translating at the boundary.

## Edition 2024 syntax

Under Edition 2024, `extern` blocks are written `unsafe extern "C" { … }`, exported symbols use `#[unsafe(no_mangle)]`, and unsafe operations inside an `unsafe fn` need their own `unsafe { … }` block (`unsafe_op_in_unsafe_fn` warns). Older examples, including much published guidance, use the pre-2024 forms and do not compile unchanged. Match the crate's edition.

## Panics

From Rust 1.81, a panic that reaches an `extern "C"` function aborts the process; it cannot unwind into C, and a `catch_unwind` outside the boundary cannot intercept it. On an older supported compiler, unwinding out of the function is undefined behavior, so the exported function itself must stop every panic. Return expected failures as error codes through ordinary `Result` handling inside the exported function. `std::panic::catch_unwind` there turns a panic into an error code only when two things hold. The build unwinds: under `panic = "abort"` the process still terminates. And the caught payload leaves the function without unwinding: dropping the `Err` value runs the payload's destructor, which can panic again and abort at the boundary. Downcast the payload: a `String` or `&'static str` drops safely. Any other type (from `panic_any`, `resume_unwind`, or `panic!(value)` in an Edition 2018 or older crate, dependencies included) can panic in `Drop`; either `std::mem::forget` it, a deliberate leak on each such panic, or abort when the contract permits termination. Even then a panic can end the process before the handler runs: a panic hook that aborts, or a destructor that panics while the stack unwinds. Promise C callers a status only for a panic that unwinds to the handler, and keep the error-code contract for expected failures.

## Errors

- **Flat enums:** give each variant an explicit discriminant and convert it to the integer error code (`impl From<Error> for c_int`).
- **Enums carrying data:** return an integer code, and expose the detail through a separate description function.
- **Error structs:** define a separate `#[repr(C)]` struct whose fields come from the C contract and are C-compatible all the way down (integers, fixed arrays, raw pointers, nested `#[repr(C)]` types), and convert with `From`. `repr(C)` on the outer struct does not give a `String`, `Vec`, or Rust-layout field a C representation; pass that data through a caller buffer or an opaque handle, as below.

Any string or buffer allocated for the caller needs a documented owner and a matching free function exported from the same library. Memory goes back to the allocator that produced it.

## Receiving strings from C

Borrow rather than copy, and convert in one small `unsafe` block:

```rust
use std::ffi::{CStr, c_char, c_int};

/// # Safety
/// `msg` must be non-null and point to a NUL-terminated string that is
/// readable through its terminator, lies within one allocation, is smaller
/// than `isize::MAX` bytes including the terminator, and stays unmodified
/// for the duration of the call.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn mylib_log(msg: *const c_char) -> c_int {
    // SAFETY: guaranteed by the caller, per the contract above.
    let msg = unsafe { CStr::from_ptr(msg) };
    let Ok(msg) = msg.to_str() else { return 1 }; // invalid UTF-8
    crate::log(msg);
    0
}
```

Document the caller's obligations in a `# Safety` section. Check for null explicitly if the API allows it. Hand-copying with `strlen`, `copy_nonoverlapping`, and `set_len` invites off-by-one errors around the NUL terminator, which can read uninitialized memory.

## Passing strings to C

- Bind the `CString` to a named variable that lives as long as C uses the pointer. A temporary inside the call expression (`f(CString::new(s)?.as_ptr())`) lives until the end of that statement. That is enough if C only reads during the call, and dangling if C keeps the pointer. `let p = CString::new(s)?.as_ptr();` dangles immediately; rustc warns about it (`dangling_pointers_from_temporaries`).
- Propagate `NulError` from `CString::new` rather than unwrapping it; interior NUL bytes are input errors.
- When C writes into a buffer, pass a `Vec<u8>` (modifying a `CString`'s contents through its pointer is undefined behavior). Read the result back up to the first NUL:

```rust
let mut buf = vec![0u8; 1024];
// SAFETY: geterr writes at most buf.len() bytes, including a NUL terminator.
unsafe { geterr(buf.as_mut_ptr().cast(), buf.len() as c_int) };
let msg = CStr::from_bytes_until_nul(&buf)?.to_str()?.to_owned();
```

- Keep ownership on the Rust side unless the C API requires a transfer. If it does, pair `CString::into_raw` with a Rust-exported function that calls `CString::from_raw` on that same pointer exactly once. `from_raw` recomputes the length, which must equal the original, so C must not move the first NUL; a string C may shorten or extend needs a buffer-and-length API instead.

## Shaping an exported API

- **Object-based design.** Stateful library types are opaque handles: Rust owns them, the caller manages them only through `create`/`destroy` functions, and the caller never sees their layout. Data exchanged with the caller uses transparent `#[repr(C)]` types with C-compatible fields, which the caller owns. All behavior is functions taking the handle.
- **Group lifetimes into the parent handle.** Fold borrowing state, such as an iterator, into the parent handle. A separately exported borrowing handle can be used by C after its parent is destroyed, or while the parent is mutated, which is undefined behavior. The folded form is `first_key(db)` and `next_key(db)` on a wrapper holding the collection and a cursor. It costs expressiveness, such as one iteration at a time per object.
- **Wrapper types.** When several related Rust types must cross the boundary, consolidate them into one wrapper struct whose methods contain no `unsafe`. Re-creating a borrow on each call (for example, a stored index and `nth()`) is safer than storing a lifetime-erased borrow, which almost always ends in undefined behavior once another call takes `&mut` to the parent.
- Each function's documentation states which pointers it accepts (only those returned by this library; before destroy, the caller stops new calls on the handle and waits for running ones, including any waiting on its lock, and for reads of keys still borrowed from the handle; if a thread other than the creator may destroy it, the handle must also be `Send`, or the documentation names the thread that must destroy it), who frees every returned allocation, and which calls may overlap on one handle. A function that creates `&mut Handle` requires the caller to keep every other call on that handle out until it returns, through synchronization that orders each call before the next, such as one caller-side mutex held around every call (waiting on a relaxed flag does not); if successive calls may come from different threads, the handle must also be `Send`, or the documentation confines it to one thread. If calls may overlap, and a compile-time check shows the concrete handle is `Sync` (for `Mutex<State>` that needs `State: Send`; otherwise keep the handle confined to one thread), borrow the handle as `&Handle`, lock its `Mutex<State>`, and borrow the protected state mutably through the guard; never create `&mut Handle` while another call may hold the lock. A pointer returned to C must stay allocated and unchanged for as long as the documentation lets C read it, including while another call advances the cursor; if the next call reuses or frees that buffer, copy the value into caller-owned storage while holding the lock instead.
