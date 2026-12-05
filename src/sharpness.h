#pragma once

#include <cstddef>
#include <cstdint>

namespace doccheck {

// The caller owns width bytes of grayscale data in each row. Rows begin
// rowStride bytes apart. At least three rows and columns are required.
double sharpnessScore(
    const std::uint8_t* pixels, std::size_t width, std::size_t height, std::size_t rowStride
);

}  // namespace doccheck
