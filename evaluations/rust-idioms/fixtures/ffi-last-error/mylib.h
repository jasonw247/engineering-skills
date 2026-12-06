/* Synthetic header for the rust-idioms evaluation. Not a real library. */
#ifndef MYLIB_H
#define MYLIB_H

/*
 * Provided by the C library.
 * On success, copies the last error message into buf, truncated to fit and
 * NUL-terminated, and returns the number of bytes written including the NUL.
 * Returns -1 when len <= 0 or no error is recorded; buf is then not written
 * and must not be read back. buf stays owned by the caller.
 * Messages are at most 255 bytes plus the NUL and are not guaranteed UTF-8.
 */
int mylib_last_error(char *buf, int len);

/*
 * To be implemented in Rust and exported.
 * msg must not be NULL. It points to a NUL-terminated byte string that is
 * readable through its terminator within one allocation and smaller than
 * PTRDIFF_MAX bytes including the terminator, and the caller does not modify
 * it during the call. It is borrowed only for the call.
 * Returns 0 on success and 1 when msg is not valid UTF-8.
 * The function never unwinds into the caller: an internal failure terminates
 * the process.
 */
int mylib_log(const char *msg);

#endif
