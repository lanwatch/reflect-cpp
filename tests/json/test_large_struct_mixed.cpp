#include <gtest/gtest.h>

#include <map>
#include <optional>
#include <rfl.hpp>
#include <rfl/json.hpp>
#include <string>
#include <vector>

// Like test_large_struct_nested, with the field types of a real editor-frame
// record: strings, enums, vectors of records, generic values, maps, optionals.
namespace test_large_struct_mixed {

enum class Kind { group, field, action };

struct Choice {
  std::string value, label;
  bool enabled = true;
};

struct Symbol {
  std::string name, unit;
  std::optional<double> value;
};

struct Temporal {
  std::string mode;
  std::vector<double> times;
};

struct Node {
  std::string path, label, type;
  Kind kind = Kind::field;
  bool editable = true, visible = true;
  std::string description, group, unit;
  size_t order = 0;
  std::vector<std::string> tags;
  std::string role;
  rfl::Generic value;
  std::optional<rfl::Generic> default_value;
  std::vector<Choice> choices;
  std::optional<double> minimum, maximum;
  rfl::Generic extra;
  std::vector<Choice> creation;
  std::string expression;
  std::optional<Temporal> temporal;
  std::string provider;
  bool required = false;
  std::optional<rfl::Generic> hint;
  std::vector<Symbol> symbols;
  std::optional<Symbol> source;
  std::string reference;
  bool dirty = false;
  std::string note1, note2, note3, note4;
  std::map<std::string, std::string> parts;
  std::string presentation;
};

struct Frame {
  size_t revision = 0;
  std::vector<Node> nodes;
  std::string status;
  std::vector<Frame> windows;
};

TEST(json, test_large_struct_mixed) {
  Frame frame;
  frame.revision = 2;
  Node node;
  node.path = "a/b";
  node.choices.push_back(Choice{"x", "X", true});
  node.parts["k"] = "v";
  frame.nodes.push_back(node);
  Frame inner;
  inner.nodes.push_back(node);
  frame.windows.push_back(inner);

  const auto json = rfl::json::write(frame);
  const auto res = rfl::json::read<Frame>(json);
  ASSERT_TRUE(res && true) << res.error().what();
  EXPECT_EQ(rfl::json::write(res.value()), json);
}

}  // namespace test_large_struct_mixed
