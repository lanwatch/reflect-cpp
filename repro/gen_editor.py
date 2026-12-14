import sys
# A stand-in for the editor frame: a 34-field record of mixed types inside a vector,
# inside records, written/read through rfl::json. argv: depth kind(write|read|both)
depth = int(sys.argv[1]); kind = sys.argv[2]
out = r'''
#include <rfl.hpp>
#include <rfl/json.hpp>
#include <map>
#include <optional>
#include <string>
#include <vector>
enum class Avail { available, unavailable, deferred };
enum class Kind { group, field, collection, entity };
enum class Interp { step, linear, smooth };
struct Key { double t = 0; rfl::Generic value{}; Interp in = Interp::step; Interp out = Interp::step; };
struct Track { Interp initial_outgoing = Interp::step; std::vector<Key> keys; };
struct Choice { rfl::Generic value{}; std::string label; Avail availability = Avail::available; std::string reason; std::string group; };
struct Creation { std::string path, label, type, element_type; std::size_t extent = 0;
  std::vector<std::string> component_labels; bool read_only = false; std::string unit;
  std::optional<double> minimum, maximum; bool relevant = true, relevance_deferred = false;
  std::string reason; std::vector<Choice> choices; std::vector<std::string> constraints; };
struct Symbol { std::string name, unit, description; bool time_dependent = false; std::string group;
  std::vector<std::string> listed_under; };
struct Temporal { bool linear = false; rfl::Generic initial{}; Track track; bool key_here = false, editable = true;
  std::string reason; bool initial_editable = true; std::string initial_reason; };
struct Provider { std::string state, source_label; std::optional<rfl::Generic> source_request, reset_request; };
struct Node {
  std::string path, parent, label; Kind kind = Kind::group; bool relevant = true, read_only = false;
  std::string reason, type, element_type; std::size_t extent = 0; std::vector<std::string> component_labels;
  std::string unit; rfl::Generic value{}; std::optional<rfl::Generic> set_request; std::vector<Choice> choices;
  std::optional<double> minimum, maximum; rfl::Generic create_value{}; std::vector<Creation> creation_fields;
  std::string rename_path; std::optional<Temporal> temporal; std::string temporal_owner;
  bool accepts_expression = false; std::optional<rfl::Generic> authored_value;
  std::vector<Symbol> expression_symbols; std::optional<Provider> provider; std::string description;
  bool collapsed = false; std::string value_label, summary, notice, role; std::map<std::string, std::string> parts;
  std::string presentation;
};
static_assert(rfl::named_tuple_t<Node>::size() == 34);
struct Frame0 { std::string id; std::vector<Node> nodes; std::vector<std::string> actions; };
'''
for d in range(1, depth + 1):
    out += f'struct Frame{d} {{ std::string name; std::optional<Frame{d-1}> inner; std::vector<Frame{d-1}> list; }};\n'
out += f'using Top = Frame{depth};\n'
if kind in ("write", "both"):
    out += 'std::string w(const Top& t) { return rfl::json::write(t); }\n'
if kind in ("read", "both"):
    out += 'rfl::Result<Top> r(const std::string& s) { return rfl::json::read<Top>(s); }\n'
print(out)
