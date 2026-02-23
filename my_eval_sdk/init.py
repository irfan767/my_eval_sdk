import os
import tempfile
import shutil
import requests


class StudentEvaluator:
    def __init__(self):
        # UPDATE THIS URL to match your actual Hugging Face Space URL!
        self.api_url = "https://irfan767-student-eval-api.hf.space/evaluate"

    def evaluate(self, pred_root: str):
        print("Zipping masks and securely sending to the evaluation server...")

        # 1. Create a hidden temporary folder
        temp_dir = tempfile.mkdtemp()
        zip_base_path = os.path.join(temp_dir, "submission")

        try:
            # 2. Zip the student's folder
            shutil.make_archive(zip_base_path, 'zip', pred_root)
            zip_file_path = zip_base_path + ".zip"

            # 3. Send the zip file to your Hugging Face API
            with open(zip_file_path, 'rb') as f:
                files = {'file': ('submission.zip', f, 'application/zip')}
                response = requests.post(self.api_url, files=files)

            # 4. Print the results returned by the server
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    print("\n===== FINAL RESULTS =====")
                    print(f"Valid pairs evaluated: {result['valid_pairs']}")
                    print(f"Mean IoU       : {result['mean_iou']:.6f}")
                    print(f"Mean Dice      : {result['mean_dice']:.6f}")
                    print(f"Mean Precision : {result['mean_prec']:.6f}")
                    return result
                else:
                    print("Evaluation Error:", result.get("message"))
                    return None
            else:
                print(f"Server Error ({response.status_code}): {response.text}")
                return None

        finally:
            # Clean up the temporary zip file so it doesn't clutter their Colab
            shutil.rmtree(temp_dir)