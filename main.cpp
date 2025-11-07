#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>

class DataProcessor {
private:
    std::vector<std::string> data;
    
public:
    DataProcessor() {}
    
    void addData(const std::string& item) {
        data.push_back(item);
    }
    
    std::string processData(size_t index) {
        if (index >= data.size()) {
            throw std::length_error("Index out of range");
        }
        return data[index];
    }
    
    size_t getDataCount() const {
        return data.size();
    }
};

void performDataProcessing(DataProcessor& processor, size_t count) {
    std::cout << "Processing data..." << std::endl;
    
    for (size_t i = 0; i < count; ++i) {
        std::string result = processor.processData(i);
        std::cout << "Result " << i << ": " << result << std::endl;
    }
}

int main() {
    DataProcessor processor;
    
    // Add some data
    processor.addData("Item 1");
    processor.addData("Item 2");
    processor.addData("Item 3");
    
    std::cout << "Total items: " << processor.getDataCount() << std::endl;
    
    // 이 라인에서 std::length_error가 발생할 수 있지만 catch되지 않음
    // Coverity 결함: UNCAUGHT_EXCEPT
    performDataProcessing(processor, 10);
    
    std::cout << "Processing complete!" << std::endl;
    
    return 0;
}
