#include "sharpness.h"

#include <opencv2/imgcodecs.hpp>

#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>

namespace {

constexpr std::string_view usage = "Использование: doccheck <файл> --threshold <порог>\n";

std::optional<double> parseThreshold(const std::string& value) {
    std::size_t end = 0;
    try {
        const double threshold = std::stod(value, &end);
        if (end == value.size() && std::isfinite(threshold) && threshold >= 0.0) {
            return threshold;
        }
    } catch (const std::logic_error&) {
        // std::stod rejects invalid and out-of-range values by throwing.
    }
    return std::nullopt;
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc == 2 && std::string_view(argv[1]) == "--help") {
        std::cout << usage;
        return 0;
    }
    if (argc != 4 || std::string_view(argv[2]) != "--threshold") {
        std::cerr << usage;
        return 2;
    }

    const auto threshold = parseThreshold(argv[3]);
    if (!threshold) {
        std::cerr << "Укажите конечный неотрицательный порог, например 120.5.\n";
        return 2;
    }

    try {
        const cv::Mat grayscale = cv::imread(argv[1], cv::IMREAD_GRAYSCALE);
        if (grayscale.empty()) {
            std::cerr << "Не удалось открыть изображение: " << argv[1] << '\n';
            return 1;
        }
        if (grayscale.rows < 3 || grayscale.cols < 3) {
            std::cerr << "Размер изображения должен быть не меньше 3 × 3 пикселей.\n";
            return 1;
        }

        const double score = doccheck::sharpnessScore(
            grayscale.ptr<std::uint8_t>(),
            static_cast<std::size_t>(grayscale.cols),
            static_cast<std::size_t>(grayscale.rows),
            grayscale.step[0]
        );
        std::cout << "Размер: " << grayscale.cols << " × " << grayscale.rows << '\n'
                  << std::setprecision(std::numeric_limits<double>::max_digits10)
                  << "Оценка резкости: " << score << '\n'
                  << "Порог: " << *threshold << '\n'
                  << "Результат: "
                  << (score < *threshold ? "лучше переснять" : "снимок достаточно резкий")
                  << '\n';
        return 0;
    } catch (const cv::Exception&) {
        std::cerr << "Не удалось открыть изображение: " << argv[1] << '\n';
        return 1;
    }
}
