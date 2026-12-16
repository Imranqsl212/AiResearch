// Capture intrinsics before either the library or the submission runs. The
// returned function lives in a V8 handle, never in a property of globalThis.
(() => {
  for (const name of ["WebAssembly", "SharedArrayBuffer", "Atomics", "Temporal"]) {
    delete globalThis[name];
    if (name in globalThis) throw new Error("unexpected capability");
  }
  // Retain explicit date parsing for the libraries, with a fixed clock.
  const NativeDate = Date;
  const construct = Reflect.construct;
  function FixedDate(...args) {
    if (!new.target) return new NativeDate(0).toString();
    return construct(NativeDate, args.length ? args : [0], new.target);
  }
  FixedDate.prototype = NativeDate.prototype;
  FixedDate.prototype.constructor = FixedDate;
  Object.assign(FixedDate, { parse: NativeDate.parse, UTC: NativeDate.UTC, now: () => 0 });
  globalThis.Date = FixedDate;
  delete Intl.DateTimeFormat;
  const { getPrototypeOf, getOwnPropertyDescriptor, hasOwn, prototype } = Object;
  const { ownKeys } = Reflect;
  const { isArray } = Array;
  const { isFinite } = Number;
  const { stringify } = JSON;
  const string = String;
  const tooLarge = {};

  // Encode exactly the JSON data model. A general JSON.stringify(value)
  // would call toJSON, drop undefined fields and silently map NaN to null.
  function encode(value) {
    let output = "";
    function append(s) {
      if (s.length + output.length > 16384) throw tooLarge;
      output += s;
    }
    function write(v, depth) {
      if (depth > 64) throw false;
      if (typeof v === "string" && v.length > 16384) throw tooLarge;
      if (v === null || typeof v === "string" || typeof v === "boolean" || isFinite(v)) {
        append(stringify(v));
        return;
      }
      if (typeof v !== "object") throw false;
      const array = isArray(v);
      const proto = getPrototypeOf(v);
      if (!array && proto !== prototype && proto !== null) throw false;
      const keys = ownKeys(v);
      const n = array ? v.length : keys.length;
      if (array && keys.length !== n + 1) throw false;
      if (n > 16384) throw tooLarge;
      append(array ? "[" : "{");
      for (let i = 0; i < n; ++i) {
        const k = keys[i];
        if (typeof k !== "string" || (array && k !== string(i))) throw false;
        const field = getOwnPropertyDescriptor(v, k);
        if (!field.enumerable || !hasOwn(field, "value")) throw false;
        if (i) append(",");
        if (!array) {
          if (k.length > 16384) throw tooLarge;
          append(stringify(k));
          append(":");
        }
        write(field.value, depth + 1);
      }
      append(array ? "]" : "}");
    }
    try {
      write(value, 0);
      return output;
    } catch (error) {
      return error === tooLarge;
    }
  }
  return async (transform, x) => encode(await transform(x));
})()
