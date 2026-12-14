"""A stand-in for a CFD application's authored-record model: Data<Field> records,
Property wrappers, entity ids and refs, owned collections, and a visitor that
recurses with a fold over the fields (index_sequence + templated lambda)."""
import sys

extra = int(sys.argv[1])  # extra plain fields in every filler record
ELEMS = 14                # filler records inside Definition

head = r'''
#include <array>
#include <concepts>
#include <cstddef>
#include <functional>
#include <initializer_list>
#include <optional>
#include <span>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>
#include <rfl.hpp>

namespace m {
template <class E> class EntityId {
 public:
  using ReflectionType = std::string;
  explicit EntityId(std::string v) : v_(std::move(v)) {}
  const std::string& string() const noexcept { return v_; }
  const std::string& reflection() const noexcept { return v_; }
  friend bool operator==(const EntityId&, const EntityId&) = default;
 private:
  std::string v_;
};
template <class E> struct EntityRef {
  using ReflectionType = EntityId<E>;
  EntityId<E> id;
  const ReflectionType& reflection() const noexcept { return id; }
  friend bool operator==(const EntityRef&, const EntityRef&) = default;
};
template <class E> class OwnedCollection {
 public:
  using value_type = E;
  using id_type = decltype(std::declval<E>().id);
  using ReflectionType = std::vector<E>;
  OwnedCollection() = default;
  explicit OwnedCollection(ReflectionType v) : items_(std::move(v)) {}
  const ReflectionType& reflection() const noexcept { return items_; }
  std::span<const E> items() const noexcept { return items_; }
  template <class Mutation> bool update(const id_type& id, Mutation&& f) {
    for (auto& e : items_) if (e.id == id) { auto c = e; f(c); e = std::move(c); return true; }
    return false;
  }
  friend bool operator==(const OwnedCollection&, const OwnedCollection&) = default;
 private:
  std::vector<E> items_;
};
template <class T> class Property {
 public:
  struct Data { T literal{}; std::optional<std::string> expression; };
  using ReflectionType = Data;
  Property() = default;
  explicit Property(T v) : v_(std::move(v)) {}
  ReflectionType reflection() const { return { v_, std::nullopt }; }
  friend bool operator==(const Property&, const Property&) = default;
 private:
  T v_{};
};
template <class T> struct is_property : std::false_type {};
template <class T> struct is_property<Property<T>> : std::true_type {};
template <class T> inline constexpr bool owned_collection = false;
template <class E> inline constexpr bool owned_collection<OwnedCollection<E>> = true;
template <class T> inline constexpr bool array_like = false;
template <class T, std::size_t N> inline constexpr bool array_like<std::array<T, N>> = true;
template <class T> inline constexpr bool sequence = false;
template <class T> inline constexpr bool sequence<std::vector<T>> = true;

template <class T> std::string entity_segment(const T& e) { return e.id.string(); }

template <class T, class Fn, std::size_t... I>
void members(Fn&& fn, std::index_sequence<I...>) {
  using Fields = typename rfl::named_tuple_t<T>::Fields;
  (fn.template operator()<rfl::tuple_element_t<I, Fields>>(), ...);
}
struct Group {}; struct Value {}; struct Structure {};

template <bool All = false, class T, class Fn>
void visit(T& record, const std::string& path, Fn& fn);

template <bool All, class Field, class T, class Fn>
void visit_member(T& record, const std::string& path, Fn& fn) {
  const std::string name = Field::name_.str();
  visit<All>(record, path.empty() ? name : path + "/" + name, fn);
}

template <bool All, class T, class Fn>
void visit(T& record, const std::string& path, Fn& fn) {
  using Type = std::remove_cvref_t<T>;
  if constexpr (is_property<Type>::value) {
    if constexpr (All) fn(path, record, Value{}); else fn(path, record);
  } else if constexpr (array_like<Type> || sequence<Type> || owned_collection<Type>) {
    if constexpr (All) fn(path, record, Group{});
    std::vector<std::string> order;
    const auto item = [&](auto& value, std::size_t index) {
      std::string segment = std::to_string(index);
      if constexpr (!array_like<Type> && requires { value.id; }) segment = entity_segment(value);
      const auto child = path.empty() ? segment : path + "/" + segment;
      if constexpr (All && !array_like<Type>) { order.push_back(segment); fn(child + "/@present", true, Structure{}); }
      visit<All>(value, child, fn);
    };
    if constexpr (owned_collection<Type>) {
      std::size_t index = 0;
      for (const auto& entity : record.items()) {
        if constexpr (std::is_const_v<T>) item(entity, index++);
        else record.update(entity.id, [&](auto& candidate) { item(candidate, index++); });
      }
    } else {
      for (std::size_t index = 0; index < record.size(); ++index) item(record[index], index);
    }
    if constexpr (All && !array_like<Type>) fn(path + "/@order", order, Structure{});
  } else if constexpr (requires { record.has_value(); *record; }) {
    if constexpr (All) fn(path + "/@present", record.has_value(), Structure{});
    if (record) visit<All>(*record, path, fn);
  } else if constexpr (requires { typename Type::ReflectionType; record.reflection(); }) {
    decltype(auto) reflected = record.reflection();
    visit<All>(reflected, path, fn);
  } else if constexpr (std::is_aggregate_v<Type> && !std::is_array_v<Type>) {
    if constexpr (All) fn(path, record, Group{});
    if constexpr (!std::is_empty_v<Type>) {
      auto view = rfl::to_view(record);
      members<Type>([&]<class Field>() {
        visit_member<All, Field>(*view.template get<Field::name_>(), path, fn);
      }, std::make_index_sequence<rfl::named_tuple_t<Type>::size()>{});
    }
  } else if constexpr (All) {
    fn(path, record, Value{});
  }
}

enum class CaptureSource { view, layout };
enum class CaptureSchedule { interval, listed, at_end };
struct AnalysisViewTag; struct LayoutTag;
struct Capture {
  EntityId<Capture> id{ "capture1" };
  std::string name = "Capture";
  CaptureSource source = CaptureSource::view;
  std::optional<EntityRef<AnalysisViewTag>> view{ EntityRef<AnalysisViewTag>{ EntityId<AnalysisViewTag>{ "flow" } } };
  std::optional<EntityRef<LayoutTag>> layout;
  CaptureSchedule schedule = CaptureSchedule::interval;
  double interval = 0.1;
  std::string times = "0.5, 1";
  bool windowed = false;
  double start = 0.0;
  double end = 1.0;
  int width = 1280;
  int height = 720;
  std::string file_pattern = "<capture>_<time>.png";
  bool enabled = true;
  bool movie = false;
  double fps = 25.0;
  int quality = 80;
  bool operator==(const Capture&) const = default;
};
'''

def filler(i):
    fs = [
        f"EntityId<R{i}Data<Field>> id{{ \"r{i}\" }};",
        "std::string name = \"n\";",
        "bool enabled = true;",
        "Field<double> a{ 0.0 };",
        "Field<double> b{ 1.0 };",
        "Field<std::string> label{ \"l\" };",
        "std::array<Field<double>, 3> v{};",
        "std::optional<EntityRef<AnalysisViewTag>> ref;",
        "int count = 0;",
        "CaptureSource kind = CaptureSource::view;",
        "std::vector<std::string> tags;",
        "Field<bool> flag{ false };",
    ] + [f"double x{k} = 0.0;" for k in range(extra)]
    body = "\n  ".join(fs)
    return (f"template <template <class> class Field> struct R{i}Data {{\n  {body}\n"
            f"  bool operator==(const R{i}Data&) const = default;\n}};\n")

parts = [head]
parts += [filler(i) for i in range(ELEMS)]
vis = "\n  ".join(f"OwnedCollection<R{i}Data<Field>> c{i};" for i in range(7)) + "\n  OwnedCollection<Capture> captures;"
parts.append(f"template <template <class> class Field> struct VisualizationData {{\n  {vis}\n"
             f"  bool operator==(const VisualizationData&) const = default;\n}};\n")
members = [f"OwnedCollection<R{i}Data<Field>> m{i};" if i % 2 == 0 else f"R{i}Data<Field> m{i};"
           for i in range(7, ELEMS)]
members += [f"Field<double> p{k}{{ 0.0 }};" for k in range(2)]
members += ["VisualizationData<Field> visualization;"]
members += [f"Field<std::string> q{k}{{ \"\" }};" for k in range(16 - len(members))]
parts.append("template <template <class> class Field> struct DefinitionData {\n  " +
             "\n  ".join(members) + "\n  bool operator==(const DefinitionData&) const = default;\n};\n")
parts.append(r'''
using Definition = DefinitionData<Property>;
using Native = DefinitionData<std::type_identity_t>;
}  // namespace m

void traverse(const m::Definition& d, m::Definition& e, const m::Native& n) {
  auto fn = [](const std::string&, const auto&, auto) {};
  auto plain = [](const std::string&, const auto&) {};
  m::visit<true>(d, "", fn);
  m::visit<true>(e, "", fn);
  m::visit<false>(d, "", plain);
  m::visit<true>(n, "", fn);
}
''')
print("\n".join(parts))
