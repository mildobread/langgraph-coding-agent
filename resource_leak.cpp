#include <iostream>
#include <fstream>
#include <string>

class FileProcessor {
private:
    std::string filename;
    
public:
    FileProcessor(const std::string& fname) : filename(fname) {}
    
    bool processFile() {
        std::ifstream file(filename);
        
        if (!file.is_open()) {
            std::cerr << "Failed to open file: " << filename << std::endl;
            return false;
        }
        
        std::string line;
        while (std::getline(file, line)) {
            std::cout << line << std::endl;
            
            // 조기 리턴으로 파일이 닫히지 않음 - RESOURCE_LEAK
            if (line.find("ERROR") != std::string::npos) {
                return false;  // 파일이 닫히지 않은 채로 리턴
            }
        }
        
        file.close();
        return true;
    }
};

int main() {
    FileProcessor processor("data.txt");
    
    // 파일에 ERROR가 있으면 리소스 누수 발생
    if (!processor.processFile()) {
        std::cerr << "Processing failed!" << std::endl;
        return 1;
    }
    
    std::cout << "Processing complete!" << std::endl;
    return 0;
}
