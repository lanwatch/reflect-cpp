#include <gtest/gtest.h>

#include <optional>
#include <rfl.hpp>
#include <rfl/json.hpp>
#include <string>
#include <vector>

// A struct with many fields, reflected for the first time deep inside other
// templates (a JSON write of a vector inside a struct inside a vector ...).
// rfl::Tuple used to compute its field offsets with a fold over nested
// instantiations, which made MSVC fail with C1202 for this.
namespace test_large_struct_nested {

struct Large {
  std::string f00{};
  int f01{};
  double f02{};
  bool f03{};
  std::optional<std::string> f04{};
  std::string f05{};
  int f06{};
  double f07{};
  bool f08{};
  std::optional<std::string> f09{};
  std::string f10{};
  int f11{};
  double f12{};
  bool f13{};
  std::optional<std::string> f14{};
  std::string f15{};
  int f16{};
  double f17{};
  bool f18{};
  std::optional<std::string> f19{};
  std::string f20{};
  int f21{};
  double f22{};
  bool f23{};
  std::optional<std::string> f24{};
  std::string f25{};
  int f26{};
  double f27{};
  bool f28{};
  std::optional<std::string> f29{};
  std::string f30{};
  int f31{};
  double f32{};
  bool f33{};
  std::optional<std::string> f34{};
  std::string f35{};
  int f36{};
  double f37{};
  bool f38{};
  std::optional<std::string> f39{};
};

struct Mid {
  std::string name;
  std::vector<Large> items;
};

struct Outer {
  std::vector<Mid> mids;
  std::optional<Mid> extra;
};

TEST(json, test_large_struct_nested) {
  Outer outer;
  Mid mid;
  mid.name = "mid";
  Large large;
  large.f00 = "x";
  large.f01 = 3;
  large.f39 = std::string("y");
  mid.items.push_back(large);
  outer.mids.push_back(mid);
  outer.extra = mid;

  const auto json = rfl::json::write(outer);
  const auto res = rfl::json::read<Outer>(json);
  ASSERT_TRUE(res && true) << res.error().what();
  EXPECT_EQ(rfl::json::write(res.value()), json);
  EXPECT_EQ(res.value().mids.at(0).items.at(0).f01, 3);
}

}  // namespace test_large_struct_nested
