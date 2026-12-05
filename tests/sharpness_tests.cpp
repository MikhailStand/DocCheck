#include "sharpness.h"

#include <array>
#include <cmath>
#include <iostream>
#include <stdexcept>

namespace {

int failures = 0;

void checkScore(const char* name, double observed, double expected) {
    if (!std::isfinite(observed) || std::abs(observed - expected) > 1e-8) {
        std::cerr << name << ": expected " << expected << ", got " << observed << '\n';
        ++failures;
    }
}

void checkRejected(
    const char* name, const std::uint8_t* pixels, std::size_t width,
    std::size_t height, std::size_t stride
) {
    try {
        doccheck::sharpnessScore(pixels, width, height, stride);
        std::cerr << name << ": expected invalid_argument\n";
        ++failures;
    } catch (const std::invalid_argument&) {
        // The input is outside the scoring function's contract.
    }
}

}  // namespace

int main() {
    std::array<std::uint8_t, 25> uniform{};
    uniform.fill(127);
    checkScore("uniform image", doccheck::sharpnessScore(uniform.data(), 5, 5, 5), 0.0);

    std::array<std::uint8_t, 25> impulse{};
    impulse[12] = 100;
    // The nine interior responses are -400, four 100s and four zeros.
    checkScore("signed impulse", doccheck::sharpnessScore(impulse.data(), 5, 5, 5), 200000.0 / 9.0);

    const std::array<std::uint8_t, 24> padded{
        0,   0, 0, 0, 255, 255,
        0, 100, 0, 0, 255, 255,
        0,   0, 0, 0, 255, 255,
        0,   0, 0, 0, 255, 255,
    };
    // The four interior responses are -400, 100, 100 and 0, with mean -50.
    checkScore("padded rows", doccheck::sharpnessScore(padded.data(), 4, 4, 6), 42500.0);

    checkRejected("empty image", nullptr, 0, 0, 0);
    checkRejected("fewer than three rows", uniform.data(), 4, 2, 4);
    checkRejected("fewer than three columns", uniform.data(), 2, 4, 2);
    checkRejected("row stride below width", uniform.data(), 4, 4, 3);
    return failures == 0 ? 0 : 1;
}
