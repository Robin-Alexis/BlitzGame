--!strict
-- Unit test runner, the built-in harness of the Roblox "rbx-unit-test" skill, typed. It finds every case module
-- under Cases, runs its tests, prints one line per test and a summary, and returns the totals.
-- Run it in a Play session, on the server (Studio command bar or MCP execute_luau):
--   require(game:GetService("ServerStorage").UnitTest.RunUnitTest)(filter?, timeoutSeconds?)
-- `filter` keeps only the case modules whose name contains it.
-- A case module returns `function(t: TestContext)`; it declares tests with t.test(name, fn) and asserts with t.expect.

local ServerStorage = game:GetService("ServerStorage")

export type Expect = {
	equal: (actual: any, expected: any) -> (),
	truthy: (value: any) -> (),
	falsy: (value: any) -> (),
	-- For floating point results.
	near: (actual: number, expected: number, tolerance: number?) -> (),
	-- Asserts that fn raises; returns the error message.
	throws: (fn: () -> ...any) -> string,
	deepEqual: (actual: any, expected: any) -> (),
}

export type TestContext = {
	test: (name: string, fn: () -> ()) -> (),
	expect: Expect,
}

export type Totals = {
	run: number,
	passed: number,
	failed: number,
}

local DEFAULT_TIMEOUT_SECONDS = 5
local DEFAULT_TOLERANCE = 1e-6

local function show(value: any): string
	if type(value) == "string" then
		return string.format("%q", value)
	end
	return tostring(value)
end

local function deepEqual(a: any, b: any): boolean
	if a == b then
		return true
	end
	if type(a) ~= "table" or type(b) ~= "table" then
		return false
	end
	for key, value in a do
		if not deepEqual(value, b[key]) then
			return false
		end
	end
	for key in b do
		if a[key] == nil then
			return false
		end
	end
	return true
end

local expect: Expect = {
	equal = function(actual: any, expected: any)
		if actual ~= expected then
			error(`expected {show(expected)}, got {show(actual)}`, 2)
		end
	end,
	truthy = function(value: any)
		if not value then
			error(`expected truthy, got {show(value)}`, 2)
		end
	end,
	falsy = function(value: any)
		if value then
			error(`expected falsy, got {show(value)}`, 2)
		end
	end,
	near = function(actual: number, expected: number, tolerance: number?)
		local margin = tolerance or DEFAULT_TOLERANCE
		if type(actual) ~= "number" or math.abs(actual - expected) > margin then
			error(`expected {show(actual)} within {show(margin)} of {show(expected)}`, 2)
		end
	end,
	throws = function(fn: () -> ...any): string
		local ok, message = pcall(fn)
		if ok then
			error("expected the function to throw, but it returned normally", 2)
		end
		return tostring(message)
	end,
	deepEqual = function(actual: any, expected: any)
		if not deepEqual(actual, expected) then
			error("tables are not deeply equal", 2)
		end
	end,
}

-- Runs one test in its own thread. The timeout only bounds tests that yield: a loop that never yields cannot be
-- stopped.
local function runOne(fn: () -> ...any, timeout: number): ("pass" | "fail" | "timeout", number, string?)
	local done, ok, message = false, false, nil :: any
	local start = os.clock()
	task.spawn(function()
		ok, message = pcall(fn)
		done = true
	end)
	local waited = 0
	while not done and waited < timeout do
		waited += task.wait()
	end
	local elapsed = if waited > 0 then waited else os.clock() - start
	if not done then
		return "timeout", elapsed, string.format("exceeded %.1fs", timeout)
	elseif ok then
		return "pass", elapsed, nil
	end
	return "fail", elapsed, tostring(message)
end

local function runModule(module: ModuleScript, timeout: number, totals: Totals)
	local loaded, cases = pcall(require, module)
	if not loaded or type(cases) ~= "function" then
		totals.run += 1
		totals.failed += 1
		warn(`[FAIL] {module.Name} | case did not return a function: {tostring(cases)}`)
		return
	end
	local context: TestContext = {
		expect = expect,
		test = function(name: string, fn: () -> ())
			totals.run += 1
			local status, elapsed, message = runOne(fn, timeout)
			if status == "pass" then
				totals.passed += 1
				print(string.format("[PASS] %s > %s (%.3fs)", module.Name, name, elapsed))
			else
				totals.failed += 1
				warn(
					string.format(
						"[%s] %s > %s (%.3fs) | %s",
						string.upper(status),
						module.Name,
						name,
						elapsed,
						message or ""
					)
				)
			end
		end,
	}
	local built, problem = pcall(cases, context)
	if not built then
		totals.run += 1
		totals.failed += 1
		warn(`[FAIL] {module.Name} | error while building cases: {tostring(problem)}`)
	end
end

return function(filter: string?, timeoutSeconds: number?): Totals
	local timeout = timeoutSeconds or DEFAULT_TIMEOUT_SECONDS
	local totals: Totals = { run = 0, passed = 0, failed = 0 }
	local start = os.clock()
	local folder = ServerStorage:WaitForChild("UnitTest"):WaitForChild("Cases")
	for _, module in folder:GetDescendants() do
		if module:IsA("ModuleScript") and (filter == nil or string.find(module.Name, filter, 1, true)) then
			runModule(module, timeout, totals)
		end
	end
	print(
		string.format(
			"[SUMMARY] %d run, %d passed, %d failed, %.3fs",
			totals.run,
			totals.passed,
			totals.failed,
			os.clock() - start
		)
	)
	return totals
end
