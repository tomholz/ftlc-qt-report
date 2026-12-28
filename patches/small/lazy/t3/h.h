#pragma once
#include <coroutine>
struct T { struct promise_type { int v = 0; T get_return_object() { return {std::coroutine_handle<promise_type>::from_promise(*this)}; } std::suspend_never initial_suspend() { return {}; } std::suspend_always final_suspend() noexcept { return {}; } void return_value(int x) { v = x; } void unhandled_exception() {} }; std::coroutine_handle<promise_type> h; };
T co(int &); extern int seen; int alias(); int tail();
