"""
Level 1 - Task 1: Data Cleaning and Preprocessing
Dataset: Stock Prices Data Set

Objectives:
- Load the dataset using pandas
- Identify and handle missing values
- Remove duplicate rows
- Standardize inconsistent data formats
"""

import pandas as pd
import numpy as np
from datetime import datetime


def load_dataset(file_path):
    """Load CSV dataset and display basic information."""
    print("Step 1: Loading Dataset")
    print("-" * 50)
    
    df = pd.read_csv(file_path)
    
    print(f"Dataset Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"Columns: {df.columns.tolist()}")
    print(f"\nFirst 5 rows:\n{df.head()}")
    print(f"\nData Types:\n{df.dtypes}")
    
    return df


def analyze_data_quality(df):
    """Analyze and report data quality issues."""
    print("\nStep 2: Analyzing Data Quality")
    print("-" * 50)

    # Missing values
    print("\nMissing Values:")
    missing = df.isnull().sum()
    for col in df.columns:
        if missing[col] > 0:
            print(f"  {col}: {missing[col]} ({missing[col]/len(df)*100:.4f}%)")

    if missing.sum() == 0:
        print("  No missing values found")

    # Duplicates
    duplicates = df.duplicated().sum()
    print(f"\nDuplicate Rows: {duplicates}")

    # Key duplicates (symbol + date)
    key_duplicates = df.duplicated(subset=['symbol', 'date']).sum()
    print(f"Duplicate Keys (symbol + date): {key_duplicates}")

    # Data types check
    print(f"\nDate Column Type: {df['date'].dtype}")
    print(f"Unique Symbols: {df['symbol'].nunique()}")

    return missing, duplicates

def extract_problematic_records(df):
    """Extract records with issues for separate analysis."""
    print("\nStep 2.5: Extracting Problematic Records")
    print("-" * 50)

    # Find rows with missing values
    rows_with_missing = df[df.isnull().any(axis=1)]

    # Find duplicate rows
    duplicate_rows = df[df.duplicated(keep=False)]

    # Find key-based duplicates
    key_duplicate_rows = df[df.duplicated(subset=['symbol', 'date'], keep=False)]

    # Find validation issues (high < low)
    validation_issues = df[df['high'] < df['low']]

    # Combine all problematic records
    problematic_records = pd.concat([
        rows_with_missing,
        duplicate_rows,
        key_duplicate_rows,
        validation_issues
    ]).drop_duplicates()

    print(f"Problematic records found: {len(problematic_records)}")

    # Create a focused version with only relevant columns
    if len(problematic_records) > 0:
        # Always include identifier columns
        focused_columns = ['symbol', 'date']

        # Add only columns that have missing values in these records
        missing_cols = problematic_records.columns[problematic_records.isnull().any()].tolist()
        focused_columns.extend([col for col in missing_cols if col not in focused_columns])

        # Create focused dataframe
        focused_issues = problematic_records[focused_columns]

        # Save focused problematic records to separate file
        issues_file = "data_issues.csv"
        focused_issues.to_csv(issues_file, index=False)
        print(f"Saved problematic records to: {issues_file}")
        print(f"Columns included: {focused_columns}")
    else:
        print("No problematic records found to save.")

    return problematic_records


def handle_missing_values(df):
    """Handle missing values using forward fill strategy."""
    print("\nStep 3: Handling Missing Values")
    print("-" * 50)
    
    df = df.sort_values(['symbol', 'date'])
    
    numeric_cols = ['open', 'high', 'low', 'close', 'volume']
    
    for col in numeric_cols:
        if df[col].isnull().sum() > 0:
            # Forward fill within each symbol group
            df[col] = df.groupby('symbol')[col].transform(
                lambda x: x.fillna(method='ffill')
            )
            # Backward fill remaining
            df[col] = df.groupby('symbol')[col].transform(
                lambda x: x.fillna(method='bfill')
            )
            # Fill any remaining with median
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].median(), inplace=True)
    
    print(f"Missing values after cleaning: {df.isnull().sum().sum()}")
    
    return df


def remove_duplicates(df):
    """Remove duplicate rows from dataset."""
    print("\nStep 4: Removing Duplicates")
    print("-" * 50)
    
    initial_count = len(df)
    
    # Remove exact duplicates
    df = df.drop_duplicates()
    
    # Remove key-based duplicates
    df = df.drop_duplicates(subset=['symbol', 'date'], keep='first')
    
    final_count = len(df)
    removed = initial_count - final_count
    
    print(f"Rows before: {initial_count}")
    print(f"Rows after: {final_count}")
    print(f"Duplicates removed: {removed}")
    
    return df


def standardize_formats(df):
    """Standardize data formats for consistency."""
    print("\nStep 5: Standardizing Data Formats")
    print("-" * 50)
    
    # Convert date to datetime
    df['date'] = pd.to_datetime(df['date'])
    print(f"Date converted to: {df['date'].dtype}")
    
    # Extract date components
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['day_of_week'] = df['date'].dt.day_name()
    df['quarter'] = df['date'].dt.quarter
    print("Added columns: year, month, day, day_of_week, quarter")
    
    # Standardize symbol column
    df['symbol'] = df['symbol'].str.upper().str.strip()
    df['symbol'] = df['symbol'].astype('category')
    print(f"Symbol standardized (uppercase, category type)")
    
    # Round price columns
    price_cols = ['open', 'high', 'low', 'close']
    for col in price_cols:
        df[col] = df[col].round(2)
    print(f"Price columns rounded to 2 decimals")
    
    # Ensure volume is integer
    df['volume'] = df['volume'].astype('int64')
    
    # Sort data
    df = df.sort_values(['symbol', 'date']).reset_index(drop=True)
    print("Data sorted by symbol and date")
    
    return df


def validate_data(df):
    """Validate cleaned data for integrity."""
    print("\nStep 6: Data Validation")
    print("-" * 50)
    
    issues = []
    
    # Check for negative values
    for col in ['open', 'high', 'low', 'close', 'volume']:
        neg_count = (df[col] < 0).sum()
        if neg_count > 0:
            issues.append(f"Negative values in {col}: {neg_count}")
    
    # Check high >= low
    invalid_hl = (df['high'] < df['low']).sum()
    if invalid_hl > 0:
        issues.append(f"Rows where high < low: {invalid_hl}")
    
    if issues:
        print("Issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("All validation checks passed")
    
    return len(issues) == 0


def save_cleaned_data(df, output_path):
    """Save cleaned dataset to CSV."""
    print("\nStep 7: Saving Cleaned Data")
    print("-" * 50)
    
    df.to_csv(output_path, index=False)
    print(f"Saved to: {output_path}")
    print(f"Final shape: {df.shape[0]} rows x {df.shape[1]} columns")


def print_summary(original_df, cleaned_df, missing_info):
    """Print cleaning summary report."""
    print("\n" + "=" * 50)
    print("DATA CLEANING SUMMARY")
    print("=" * 50)
    
    print(f"\nOriginal Dataset:")
    print(f"  Rows: {original_df.shape[0]}")
    print(f"  Columns: {original_df.shape[1]}")
    
    print(f"\nIssues Found:")
    print(f"  Missing in 'open': {original_df['open'].isnull().sum()}")
    print(f"  Missing in 'high': {original_df['high'].isnull().sum()}")
    print(f"  Missing in 'low': {original_df['low'].isnull().sum()}")
    print(f"  Duplicates: {original_df.duplicated().sum()}")
    
    print(f"\nCleaning Actions:")
    print(f"  - Handled missing values (forward/backward fill)")
    print(f"  - Removed duplicates")
    print(f"  - Converted date to datetime")
    print(f"  - Added date components")
    print(f"  - Standardized symbol column")
    print(f"  - Rounded price columns")
    
    print(f"\nCleaned Dataset:")
    print(f"  Rows: {cleaned_df.shape[0]}")
    print(f"  Columns: {cleaned_df.shape[1]}")
    
    print("\n" + "=" * 50)


def main():
    """Main function to execute data cleaning pipeline."""
    
    # Configuration
    input_file = "2) Stock Prices Data Set.csv"
    output_file = "cleaned_stock_data.csv"
    
    print("=" * 50)
    print("DATA CLEANING AND PREPROCESSING")
    print("=" * 50)
    
    # Step 1: Load data
    df = load_dataset(input_file)
    original_df = df.copy()
    
    # Step 2: Analyze data quality
    missing_info, duplicates = analyze_data_quality(df)

    # Step 2.5: Extract problematic records before cleaning
    problematic_records = extract_problematic_records(df)
    
    # Step 3: Handle missing values
    df = handle_missing_values(df)
    
    # Step 4: Remove duplicates
    df = remove_duplicates(df)
    
    # Step 5: Standardize formats
    df = standardize_formats(df)
    
    # Step 6: Validate data
    validate_data(df)
    
    # Step 7: Save cleaned data
    save_cleaned_data(df, output_file)
    
    # Print summary
    print_summary(original_df, df, missing_info)
    
    print("\nData cleaning completed successfully!")
    
    return df


if __name__ == "__main__":
    cleaned_data = main()
