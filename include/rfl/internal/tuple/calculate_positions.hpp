#ifndef RFL_INTERNAL_TUPLE_CALCULATE_POSITIONS_HPP_
#define RFL_INTERNAL_TUPLE_CALCULATE_POSITIONS_HPP_

#include <array>
#include <cstddef>

namespace rfl::internal::tuple {

/// The byte offset of each of Types in a tuple laid out in order, followed by
/// the end of the last one. A single loop rather than a fold over nested
/// instantiations, so the instantiation depth does not grow with the number of
/// types (MSVC C1202 on large structs reflected inside other templates).
template <class... Types>
consteval auto calculate_positions() {
  constexpr std::array<unsigned long, sizeof...(Types)> sizes{sizeof(Types)...};
  constexpr std::array<unsigned long, sizeof...(Types)> aligns{
      alignof(Types)...};
  std::array<unsigned long, sizeof...(Types) + 1> positions{};
  unsigned long last = 0;
  for (std::size_t i = 0; i < sizeof...(Types); ++i) {
    if (last % aligns[i] != 0) {
      last += aligns[i] - last % aligns[i];
    }
    positions[i] = last;
    last += sizes[i];
  }
  positions[sizeof...(Types)] = last;
  return positions;
}

}  // namespace rfl::internal::tuple

#endif
