// A single-use V8 embedder. No Node initialization, host objects, file
// loaders or JS-callable host callbacks. Run only through the Python API.
#include <libplatform/libplatform.h>
#include <sandbox.h>
#include <sys/resource.h>
#include <unistd.h>
#include <v8.h>

#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>

using namespace v8;
namespace {
constexpr size_t MiB = 1024 * 1024;
constexpr int infrastructure = 70;
constexpr int out_of_memory = 71;

// On exit discard all state, including pending jobs. Nothing is reused.
[[noreturn]] void fail(const char* category) {
  puts(category);
  fflush(stdout);
  _exit(0);
}

void limit(int kind, rlim_t maximum) {
  rlimit bound{maximum, maximum};
  if (setrlimit(kind, &bound)) _exit(infrastructure);
}

class Buffers final : public ArrayBuffer::Allocator {
  size_t used = 0;

 public:
  size_t MaxAllocationSize() const override { return 16 * MiB; }
  void* Allocate(size_t n) override {
    if (n > MaxAllocationSize() - used) return nullptr;
    void* p = calloc(n, 1);
    if (p) used += n;
    return p;
  }
  void* AllocateUninitialized(size_t n) override { return Allocate(n); }
  void Free(void* p, size_t n) override {
    used -= n;
    free(p);
  }
};

using Registry = std::map<std::string, Local<Module>>;

std::string utf8(Isolate* vm, Local<Value> text) {
  String::Utf8Value bytes(vm, text);
  if (!*bytes) _exit(out_of_memory);
  return std::string(*bytes, bytes.length());
}

// Look up exact in-memory ESM specifiers. Never resolve a path.
MaybeLocal<Module> resolve(Local<Context>, Local<String> name,
                           Local<FixedArray> attributes, Local<Module>) {
  auto vm = Isolate::GetCurrent();
  auto& modules = *static_cast<Registry*>(vm->GetData(0));
  auto found = modules.find(utf8(vm, name));
  if (attributes->Length() == 0 && found != modules.end()) return found->second;
  vm->ThrowException(String::NewFromUtf8Literal(vm, "unsupported import"));
  return {};
}

MaybeLocal<Module> compile(Isolate* vm, Local<String> name, Local<String> text) {
  ScriptOrigin origin(name, 0, 0, false, -1, {}, false, false, true);
  ScriptCompiler::Source source(text, origin);
  return ScriptCompiler::CompileModule(vm, &source);
}

Local<Value> settle(Isolate* vm, MaybeLocal<Value> result, bool trusted) {
  Local<Value> value;
  if (result.ToLocal(&value) && value->IsPromise()) {
    vm->PerformMicrotaskCheckpoint();
    auto promise = value.As<Promise>();
    if (promise->State() == Promise::kFulfilled) return promise->Result();
    if (!trusted && promise->State() == Promise::kPending) fail("pending");
  }
  if (trusted) _exit(infrastructure);
  fail("exception");
}

// The payload is a host-created JSON object. Only the code string is
// submitted source. Only the input value will be passed to transform.
Local<Object> receive(Local<Context> context) {
  std::string bytes;
  char buffer[16384];
  while (size_t n = fread(buffer, 1, sizeof(buffer), stdin)) {
    bytes.append(buffer, n);
    if (bytes.size() > 2 * MiB) _exit(infrastructure);
  }
  if (!feof(stdin)) _exit(infrastructure);
  fclose(stdin);
  auto text = String::NewFromUtf8(Isolate::GetCurrent(), bytes.data(),
                                 NewStringType::kNormal, bytes.size()).ToLocalChecked();
  return JSON::Parse(context, text).ToLocalChecked().As<Object>();
}
}  // namespace

int main() {
  limit(RLIMIT_CORE, 0);
  limit(RLIMIT_FSIZE, 32768);
  limit(RLIMIT_NOFILE, 32);
  limit(RLIMIT_CPU, 2);
  alarm(4);
  if (std::string(V8::GetVersion()) != "14.6.202.34-node.35") _exit(infrastructure);
  V8::SetFlagsFromString("--jitless --single-threaded --disallow-code-generation-from-strings "
                         "--random-seed=1");
  auto platform = platform::NewSingleThreadedDefaultPlatform();
  V8::InitializePlatform(platform.get());
  if (!V8::Initialize()) _exit(infrastructure);
  Buffers buffers;
  Isolate::CreateParams params;
  params.array_buffer_allocator = &buffers;
  params.constraints.set_max_old_generation_size_in_bytes(64 * MiB);
  params.constraints.set_max_young_generation_size_in_bytes(16 * MiB);
  params.oom_error_callback = [](const char*, const OOMDetails&) { _exit(out_of_memory); };
  auto vm = Isolate::New(params);
  Isolate::Scope scope(vm);
  HandleScope handles(vm);
  vm->SetMicrotasksPolicy(MicrotasksPolicy::kExplicit);
  auto context = Context::New(vm);
  Context::Scope active(context);
  context->AllowCodeGenerationFromStrings(false);
  char* error = nullptr;
  if (sandbox_init("(version 1)(deny default)", 0, &error)) _exit(infrastructure);

  auto request = receive(context);
  auto get = [&](const char* key) {
    return request->Get(context, String::NewFromUtf8(vm, key).ToLocalChecked()).ToLocalChecked();
  };
  auto code = get("code").As<String>();
  auto input = get("input");
  auto package = utf8(vm, get("name"));
  auto sources = get("modules").As<Array>();
  auto helper = Script::Compile(context, get("bridge").As<String>()).ToLocalChecked();
  auto run = helper->Run(context).ToLocalChecked().As<Function>();
  Registry modules;
  vm->SetData(0, &modules);
  for (uint32_t i = 0; i < sources->Length(); ++i) {
    auto pair = sources->Get(context, i).ToLocalChecked().As<Array>();
    auto name = pair->Get(context, 0).ToLocalChecked().As<String>();
    auto text = pair->Get(context, 1).ToLocalChecked().As<String>();
    modules.emplace(utf8(vm, name), compile(vm, name, text).ToLocalChecked());
  }
  auto library = modules.at(package);
  if (!library->InstantiateModule(context, resolve).FromMaybe(false)) _exit(infrastructure);
  settle(vm, library->Evaluate(context), true);
  modules.clear();
  modules.emplace(package, library);
  puts("ISOLATED");
  fflush(stdout);

  TryCatch caught(vm);
  Local<Module> user;
  if (!compile(vm, String::NewFromUtf8Literal(vm, "adapter.mjs"), code).ToLocal(&user))
    fail("syntax");
  if (!user->InstantiateModule(context, resolve).FromMaybe(false)) fail("interface");
  settle(vm, user->Evaluate(context), false);
  auto exports = user->GetModuleNamespace().As<Object>();
  Local<Value> fn;
  if (!exports->Get(context, String::NewFromUtf8Literal(vm, "transform")).ToLocal(&fn) ||
      !fn->IsFunction()) fail("interface");
  Local<Value> args[] = {fn, input};
  auto output = settle(vm, run->Call(context, Undefined(vm), 2, args), false);
  if (!output->IsString()) fail(output->IsTrue() ? "size" : "type");
  auto encoded = utf8(vm, output);
  if (encoded.size() > 16384) fail("size");
  puts("ok");
  fwrite(encoded.data(), 1, encoded.size(), stdout);
  fflush(stdout);
  _exit(0);
}
