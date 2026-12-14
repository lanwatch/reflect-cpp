#include <gtest/gtest.h>

#include <cstddef>
#include <string>

#include "rfl/internal/tuple/calculate_positions.hpp"

namespace test_tuple_positions {

using rfl::internal::tuple::calculate_positions;

struct alignas(16) Wide {
  char c;
};

// The offsets of a tuple laid out in order, then its end.
static_assert(calculate_positions<>().size() == 1);
static_assert(calculate_positions<>()[0] == 0);
static_assert(calculate_positions<char>()[0] == 0);
static_assert(calculate_positions<char>()[1] == 1);
static_assert(calculate_positions<char, int>()[1] == 4);
static_assert(calculate_positions<char, int>()[2] == 8);
static_assert(calculate_positions<char, Wide, char, double>()[1] == 16);
static_assert(calculate_positions<char, Wide, char, double>()[2] == 32);
static_assert(calculate_positions<char, Wide, char, double>()[3] == 40);
static_assert(calculate_positions<std::string, char>()[1] == sizeof(std::string));

TEST(json, test_tuple_positions) { SUCCEED(); }

}  // namespace test_tuple_positions
