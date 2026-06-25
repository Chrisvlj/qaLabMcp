import sys
import json
import importlib.util

def load_server():
    spec = importlib.util.spec_from_file_location("server", "server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def main():
    if len(sys.argv) < 3:
        print(json.dumps({"error": "Usage: python test_wrapper.py <function_name> <args_json_file>"}))
        sys.exit(1)
    
    function_name = sys.argv[1]
    args_file = sys.argv[2]
    
    try:
        with open(args_file, 'r', encoding='utf-8') as f:
            args = json.load(f)
    except FileNotFoundError:
        print(json.dumps({"error": f"File not found: {args_file}"}))
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}))
        sys.exit(1)
    
    server = load_server()
    
    if not hasattr(server, function_name):
        print(json.dumps({"error": f"Function {function_name} not found"}))
        sys.exit(1)
    
    func = getattr(server, function_name)
    result = func(**args)
    print(json.dumps(result))

if __name__ == "__main__":
    main()
