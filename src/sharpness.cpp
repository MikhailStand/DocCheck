#include "sharpness.h"

#include <stdexcept>

double doccheck::sharpnessScore(
    const std::uint8_t* pixels, std::size_t width, std::size_t height, std::size_t rowStride
) {
    if (pixels == nullptr || width < 3 || height < 3 || rowStride < width) {
        throw std::invalid_argument("Expected a grayscale image of at least 3 by 3 pixels");
    }

    std::size_t count = 0;
    double mean = 0.0;
    double squaredDeviations = 0.0;
    for (std::size_t y = 1; y < height - 1; ++y) {
        const auto* row = pixels + y * rowStride;
        const auto* above = row - rowStride;
        const auto* below = row + rowStride;
        for (std::size_t x = 1; x < width - 1; ++x) {
            const int response = above[x] + below[x] + row[x - 1] + row[x + 1] - 4 * row[x];

            // Welford's update keeps the mean and variance in one pass.
            ++count;
            const double delta = response - mean;
            mean += delta / static_cast<double>(count);
            squaredDeviations += delta * (response - mean);
        }
    }
    return squaredDeviations / static_cast<double>(count);
}
