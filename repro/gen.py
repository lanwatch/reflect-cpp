"""Generate a translation unit: D nested levels of F-field structs, reflected at depth."""
import sys

F, D, kind = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
simple = ["std::string", "int", "double", "bool", "std::optional<std::string>",
          "std::vector<double>", "std::optional<double>", "long long"]
out = ["#include <optional>", "#include <string>", "#include <vector>",
       "#include <type_traits>", "#include <utility>", "#include <rfl.hpp>"]
if kind == "json":
    out.append("#include <rfl/json.hpp>")
for k in range(D + 1):
    out.append(f"struct L{k} {{")
    out.append("  static constexpr bool level = true;")
    n = F - 1
    for i in range(n):
        out.append(f"  {simple[i % len(simple)]} f{i:03d}{{}};")
    out.append(f"  std::vector<L{k-1}> child;" if k else f"  {simple[n % len(simple)]} f{n:03d}{{}};")
    out.append("};")
if kind == "walk":
    out.append("""
template <class T> struct is_vec : std::false_type {};
template <class X> struct is_vec<std::vector<X>> : std::true_type {};
template <class T> constexpr int walk_type();
template <class Fields, std::size_t... Is>
constexpr int walk_fields(std::index_sequence<Is...>) {
  return (0 + ... + walk_type<typename rfl::tuple_element_t<Is, Fields>::Type>());
}
template <class T> constexpr int walk_type() {
  if constexpr (is_vec<T>::value) {
    return walk_type<typename T::value_type>();
  } else if constexpr (requires { T::level; }) {
    using Fields = typename rfl::named_tuple_t<T>::Fields;
    return walk_fields<Fields>(std::make_index_sequence<rfl::named_tuple_t<T>::size()>{});
  } else {
    return 1;
  }
}
""")
    out.append(f"static_assert(walk_type<L{D}>() > 0);")
else:
    out.append(f"std::string write_it(const L{D}& x) {{ return rfl::json::write(x); }}")
    out.append(f"rfl::Result<L{D}> read_it(const std::string& s) {{ return rfl::json::read<L{D}>(s); }}")
print("\n".join(out))
