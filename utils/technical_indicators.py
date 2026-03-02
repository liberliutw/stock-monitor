"""
技術指標計算模組
"""
import pandas as pd
import numpy as np


class TechnicalIndicators:
    @staticmethod
    def calculate_ma(df, period=20):
        """
        計算移動平均線 (Moving Average)

        Args:
            df: DataFrame with 'Close' column
            period: 週期

        Returns:
            Series: MA values
        """
        return df['Close'].rolling(window=period).mean()

    @staticmethod
    def calculate_ema(df, period=12):
        """
        計算指數移動平均線 (Exponential Moving Average)

        Args:
            df: DataFrame with 'Close' column
            period: 週期

        Returns:
            Series: EMA values
        """
        return df['Close'].ewm(span=period, adjust=False).mean()

    @staticmethod
    def calculate_rsi(df, period=14):
        """
        計算相對強弱指標 (Relative Strength Index)

        Args:
            df: DataFrame with 'Close' column
            period: 週期

        Returns:
            Series: RSI values
        """
        delta = df['Close'].diff()

        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    @staticmethod
    def calculate_macd(df, fast_period=12, slow_period=26, signal_period=9):
        """
        計算移動平均收斂發散指標 (MACD)

        Args:
            df: DataFrame with 'Close' column
            fast_period: 快線週期
            slow_period: 慢線週期
            signal_period: 訊號線週期

        Returns:
            tuple: (MACD line, Signal line, Histogram)
        """
        ema_fast = df['Close'].ewm(span=fast_period, adjust=False).mean()
        ema_slow = df['Close'].ewm(span=slow_period, adjust=False).mean()

        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    @staticmethod
    def calculate_bollinger_bands(df, period=20, std_dev=2):
        """
        計算布林通道 (Bollinger Bands)

        Args:
            df: DataFrame with 'Close' column
            period: 週期
            std_dev: 標準差倍數

        Returns:
            tuple: (Upper band, Middle band, Lower band)
        """
        middle_band = df['Close'].rolling(window=period).mean()
        std = df['Close'].rolling(window=period).std()

        upper_band = middle_band + (std * std_dev)
        lower_band = middle_band - (std * std_dev)

        return upper_band, middle_band, lower_band

    @staticmethod
    def calculate_all_indicators(df):
        """
        計算所有技術指標

        Args:
            df: DataFrame with OHLCV data

        Returns:
            DataFrame: 包含所有技術指標的 DataFrame
        """
        result_df = df.copy()

        # 移動平均線
        result_df['MA5'] = TechnicalIndicators.calculate_ma(df, 5)
        result_df['MA10'] = TechnicalIndicators.calculate_ma(df, 10)
        result_df['MA20'] = TechnicalIndicators.calculate_ma(df, 20)
        result_df['MA60'] = TechnicalIndicators.calculate_ma(df, 60)

        # EMA
        result_df['EMA12'] = TechnicalIndicators.calculate_ema(df, 12)
        result_df['EMA26'] = TechnicalIndicators.calculate_ema(df, 26)

        # RSI
        result_df['RSI'] = TechnicalIndicators.calculate_rsi(df, 14)

        # MACD
        macd_line, signal_line, histogram = TechnicalIndicators.calculate_macd(df)
        result_df['MACD'] = macd_line
        result_df['MACD_Signal'] = signal_line
        result_df['MACD_Histogram'] = histogram

        # Bollinger Bands
        upper, middle, lower = TechnicalIndicators.calculate_bollinger_bands(df)
        result_df['BB_Upper'] = upper
        result_df['BB_Middle'] = middle
        result_df['BB_Lower'] = lower

        return result_df

    @staticmethod
    def analyze_technical_signals(df):
        """
        分析技術指標信號

        Args:
            df: DataFrame with technical indicators

        Returns:
            dict: 技術分析結果
        """
        if df is None or df.empty:
            return None

        # 計算所有技術指標
        df_with_indicators = TechnicalIndicators.calculate_all_indicators(df)

        # 取得最新資料
        latest = df_with_indicators.iloc[-1]
        previous = df_with_indicators.iloc[-2] if len(df_with_indicators) > 1 else latest

        signals = []
        signal_scores = []

        # 分析 MA 趨勢
        if pd.notna(latest['MA5']) and pd.notna(latest['MA20']):
            if latest['MA5'] > latest['MA20']:
                signals.append("短期均線多頭排列")
                signal_scores.append(1)
            else:
                signals.append("短期均線空頭排列")
                signal_scores.append(-1)

        # 分析 RSI
        if pd.notna(latest['RSI']):
            if latest['RSI'] > 70:
                signals.append(f"RSI 超買 ({latest['RSI']:.2f})")
                signal_scores.append(-1)
            elif latest['RSI'] < 30:
                signals.append(f"RSI 超賣 ({latest['RSI']:.2f})")
                signal_scores.append(1)
            else:
                signals.append(f"RSI 中性 ({latest['RSI']:.2f})")
                signal_scores.append(0)

        # 分析 MACD
        if pd.notna(latest['MACD']) and pd.notna(latest['MACD_Signal']):
            if latest['MACD'] > latest['MACD_Signal'] and previous['MACD'] <= previous['MACD_Signal']:
                signals.append("MACD 黃金交叉")
                signal_scores.append(1)
            elif latest['MACD'] < latest['MACD_Signal'] and previous['MACD'] >= previous['MACD_Signal']:
                signals.append("MACD 死亡交叉")
                signal_scores.append(-1)
            elif latest['MACD'] > latest['MACD_Signal']:
                signals.append("MACD 多頭")
                signal_scores.append(0.5)
            else:
                signals.append("MACD 空頭")
                signal_scores.append(-0.5)

        # 分析布林通道
        if pd.notna(latest['BB_Upper']) and pd.notna(latest['BB_Lower']):
            if latest['Close'] > latest['BB_Upper']:
                signals.append("突破布林通道上軌")
                signal_scores.append(0.5)
            elif latest['Close'] < latest['BB_Lower']:
                signals.append("跌破布林通道下軌")
                signal_scores.append(-0.5)

        # 計算綜合分數
        avg_score = sum(signal_scores) / len(signal_scores) if signal_scores else 0

        # 判斷整體趨勢
        if avg_score > 0.3:
            trend = "偏多"
            recommendation = "技術面偏多，可考慮買進"
        elif avg_score < -0.3:
            trend = "偏空"
            recommendation = "技術面偏空，建議觀望或減碼"
        else:
            trend = "中性"
            recommendation = "技術面中性，建議觀望"

        return {
            'trend': trend,
            'score': round(avg_score, 2),
            'recommendation': recommendation,
            'signals': signals,
            'indicators': {
                'MA5': round(latest['MA5'], 2) if pd.notna(latest['MA5']) else None,
                'MA20': round(latest['MA20'], 2) if pd.notna(latest['MA20']) else None,
                'RSI': round(latest['RSI'], 2) if pd.notna(latest['RSI']) else None,
                'MACD': round(latest['MACD'], 2) if pd.notna(latest['MACD']) else None,
                'MACD_Signal': round(latest['MACD_Signal'], 2) if pd.notna(latest['MACD_Signal']) else None
            }
        }
