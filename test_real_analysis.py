#!/usr/bin/env python3
"""
Test script to verify different STL files produce different analysis results.
"""
import requests
import sys
import json

def test_conversion(stl_file_path, name):
    """Test conversion of a specific STL file"""
    print(f"\n{'='*50}")
    print(f"Testing: {name}")
    print(f"File: {stl_file_path}")
    print(f"{'='*50}")
    
    url = 'http://localhost:8000/api/convert'
    
    try:
        with open(stl_file_path, 'rb') as f:
            files = {'file': f}
            data = {'validation_mode': 'standard'}
            
            response = requests.post(url, files=files, data=data)
            
            if response.status_code == 200:
                result = response.json()
                
                # Extract key metrics
                predicted_shape = result.get('predicted_shape', 'Unknown')
                confidence = result.get('confidence', 0)
                validation_summary = result.get('validation_summary', {})
                pass_rate = validation_summary.get('pass_rate', 0)
                
                print(f"✓ Predicted Shape: {predicted_shape}")
                print(f"✓ Confidence: {confidence:.2f}")
                print(f"✓ Quality Score: {pass_rate:.2%}")
                print(f"✓ Processing Time: {result.get('processing_time', 0):.2f}s")
                
                return {
                    'shape': predicted_shape,
                    'confidence': confidence,
                    'quality': pass_rate,
                    'time': result.get('processing_time', 0)
                }
            else:
                print(f"✗ Error: {response.status_code} - {response.text}")
                return None
                
    except Exception as e:
        print(f"✗ Exception: {e}")
        return None

def main():
    """Main test function"""
    print("Testing STL to STEP Converter - Real vs Mock Data Check")
    
    test_files = [
        ('/home/abel/Documents/Universtat/First year/First Semester/Data Driven Engineering (DDE)/Implementation/backend/test_files/sphere_r7.stl', 'Sphere (r=7)'),
        ('/home/abel/Documents/Universtat/First year/First Semester/Data Driven Engineering (DDE)/Implementation/backend/test_files/cube_10x10x10.stl', 'Cube (10×10×10)'),
        ('/home/abel/Documents/Universtat/First year/First Semester/Data Driven Engineering (DDE)/Implementation/backend/test_files/cylinder_r5_h20.stl', 'Cylinder (r=5, h=20)'),
        ('/home/abel/Documents/Universtat/First year/First Semester/Data Driven Engineering (DDE)/Implementation/backend/test_files/cone_r6_h15.stl', 'Cone (r=6, h=15)')
    ]
    
    results = []
    
    for file_path, name in test_files:
        result = test_conversion(file_path, name)
        if result:
            results.append((name, result))
    
    # Summary analysis
    print(f"\n{'='*60}")
    print("SUMMARY: Analysis Results Comparison")
    print(f"{'='*60}")
    
    if len(results) >= 2:
        shapes = [r[1]['shape'] for r in results]
        confidences = [r[1]['confidence'] for r in results]
        qualities = [r[1]['quality'] for r in results]
        
        unique_shapes = len(set(shapes))
        confidence_range = max(confidences) - min(confidences)
        quality_range = max(qualities) - min(qualities)
        
        print(f"Different shapes detected: {unique_shapes}/{len(results)}")
        print(f"Confidence range: {confidence_range:.3f}")
        print(f"Quality score range: {quality_range:.3f}")
        
        if unique_shapes == 1 and confidence_range < 0.1 and quality_range < 0.1:
            print("⚠️  WARNING: Results appear to be hardcoded/identical!")
            print("   All geometries show same shape, confidence, and quality.")
            return False
        else:
            print("✓ SUCCESS: Real analysis detected!")
            print("   Different geometries produce different results.")
            return True
    else:
        print("❌ ERROR: Insufficient test results")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)